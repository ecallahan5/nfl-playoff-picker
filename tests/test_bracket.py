"""Unit tests for lookups, season configuration, bracket scoring, and analytics."""

from __future__ import annotations

import unittest

import bracket
import lookups
import season

SAMPLE_SEEDS = {
    "AFC": {1: "DEN", 2: "NE", 3: "JAX", 4: "PIT", 5: "HOU", 6: "BUF", 7: "LAC"},
    "NFC": {1: "SEA", 2: "CHI", 3: "PHI", 4: "CAR", 5: "LAR", 6: "SF", 7: "GB"},
}

SAMPLE_COMPLETE_RESULTS = {
    "AFC": {"wc": ["NE", "BUF", "HOU"], "div": ["DEN", "NE"], "conf": "NE"},
    "NFC": {"wc": ["CHI", "SF", "LAR"], "div": ["SEA", "LAR"], "conf": "SEA"},
    "pro_bowl": "NFC",
    "super_bowl": "SEA",
}


class TestLookups(unittest.TestCase):
    def test_all_32_teams_present_with_valid_helmets(self) -> None:
        self.assertEqual(len(lookups.TEAMS), 32)
        for team in lookups.TEAMS:
            self.assertTrue(team["helmet"].endswith(".png"), f"Bad helmet URL: {team}")

    def test_saints_helmet_typo_fixed(self) -> None:
        self.assertTrue(lookups.get_helmet_url("NO").endswith(".png"))

    def test_label_formatting_and_parsing(self) -> None:
        label = lookups.format_seed_label(1, "SEA")
        self.assertEqual(label, "1. Seattle Seahawks")
        self.assertEqual(lookups.parse_seed_label(label), (1, "Seattle Seahawks"))
        self.assertEqual(lookups.get_slug_from_label(label), "SEA")
        self.assertEqual(lookups.get_slug_from_label("sea"), "SEA")
        self.assertEqual(lookups.get_helmet_url(label), lookups.get_helmet_url("SEA"))


class TestSeasonConfigAndArchive(unittest.TestCase):
    def test_all_seasons_have_valid_seeds_and_results(self) -> None:
        all_seasons = season.get_all_seasons()
        self.assertIn(2027, all_seasons)
        self.assertIn(2026, all_seasons)
        self.assertEqual(list(all_seasons.keys())[0], 2027)

        for year, cfg in all_seasons.items():
            for conf in ("AFC", "NFC"):
                self.assertEqual(set(cfg["seeds"][conf].keys()), {1, 2, 3, 4, 5, 6, 7})
                slugs = list(cfg["seeds"][conf].values())
                self.assertEqual(len(slugs), len(set(slugs)), f"Duplicate seeds in {year} {conf}")
                for slug in slugs:
                    team = lookups.get_team(slug)
                    self.assertEqual(team["conf"], conf, f"{slug} is not in {conf}")

            normalized = bracket.normalize_results(cfg["results"], cfg["seeds"])
            self.assertEqual(set(normalized.keys()), {"wc", "div", "conf", "pro", "sb"})

    def test_2027_and_2026_metadata(self) -> None:
        s2027 = season.get_season(2027)
        self.assertEqual(s2027["super_bowl_name"], "Super Bowl LXI")
        self.assertEqual(s2027["worksheet_name"], "2027")
        self.assertFalse(s2027["entries_open"])
        self.assertFalse(bracket.has_pro_bowl(s2027["scoring"]))
        self.assertEqual(bracket.total_games(s2027["scoring"]), 13)
        self.assertFalse(bracket.is_season_complete(s2027["results"], s2027["seeds"], s2027["scoring"]))

        s2026 = season.get_season(2026)
        self.assertEqual(s2026["super_bowl_name"], "Super Bowl LX")
        self.assertIsNone(s2026["worksheet_name"])
        self.assertTrue(bracket.has_pro_bowl(s2026["scoring"]))
        self.assertEqual(bracket.total_games(s2026["scoring"]), 14)
        self.assertTrue(bracket.is_season_complete(s2026["results"], s2026["seeds"], s2026["scoring"]))


class TestBracketReseeding(unittest.TestCase):
    def test_wild_card_matchups(self) -> None:
        afc_wc = bracket.get_wild_card_matchups("AFC", SAMPLE_SEEDS)
        self.assertEqual(
            afc_wc,
            [
                ("7. Los Angeles Chargers", "2. New England Patriots"),
                ("6. Buffalo Bills", "3. Jacksonville Jaguars"),
                ("5. Houston Texans", "4. Pittsburgh Steelers"),
            ],
        )

    def test_divisional_reseeding_top_seed_hosts_lowest_remaining(self) -> None:
        div = bracket.get_divisional_matchups(
            "AFC",
            ["2. New England Patriots", "6. Buffalo Bills", "5. Houston Texans"],
            SAMPLE_SEEDS,
        )
        self.assertEqual(
            div,
            [
                ("6. Buffalo Bills", "1. Denver Broncos"),
                ("5. Houston Texans", "2. New England Patriots"),
            ],
        )

    def test_divisional_reseeding_with_7_seed_upset(self) -> None:
        div = bracket.get_divisional_matchups(
            "NFC",
            ["7. Green Bay Packers", "3. Philadelphia Eagles", "4. Carolina Panthers"],
            SAMPLE_SEEDS,
        )
        self.assertEqual(
            div,
            [
                ("7. Green Bay Packers", "1. Seattle Seahawks"),
                ("4. Carolina Panthers", "3. Philadelphia Eagles"),
            ],
        )

    def test_divisional_incomplete_returns_none(self) -> None:
        self.assertIsNone(
            bracket.get_divisional_matchups(
                "AFC",
                ["2. New England Patriots", None, "5. Houston Texans"],
                SAMPLE_SEEDS,
            )
        )

    def test_conference_and_super_bowl_matchups(self) -> None:
        nfc_conf = bracket.get_conference_matchup(
            ["1. Seattle Seahawks", "5. Los Angeles Rams"]
        )
        self.assertEqual(nfc_conf, ("5. Los Angeles Rams", "1. Seattle Seahawks"))

        sb = bracket.get_super_bowl_matchup(
            "2. New England Patriots", "1. Seattle Seahawks"
        )
        self.assertEqual(sb, ("2. New England Patriots", "1. Seattle Seahawks"))
        self.assertIsNone(bracket.get_super_bowl_matchup("2. New England Patriots", None))


class TestScoringEliminationAndAnalytics(unittest.TestCase):
    def setUp(self) -> None:
        self.perfect_entry = {
            "Name": "Alice",
            "WC1": "2. New England Patriots",
            "WC2": "6. Buffalo Bills",
            "WC3": "5. Houston Texans",
            "WC4": "2. Chicago Bears",
            "WC5": "6. San Francisco 49ers",
            "WC6": "5. Los Angeles Rams",
            "D1": "1. Denver Broncos",
            "D2": "2. New England Patriots",
            "D3": "1. Seattle Seahawks",
            "D4": "5. Los Angeles Rams",
            "AFC": "2. New England Patriots",
            "NFC": "1. Seattle Seahawks",
            "PB": "NFC",
            "SB": "1. Seattle Seahawks",
        }
        self.partial_entry = {
            "Name": "Bob",
            "WC1": " 2. New England Patriots ",
            "WC2": "3. Jacksonville Jaguars",
            "WC3": "4. Pittsburgh Steelers",
            "WC4": "7. Green Bay Packers",
            "WC5": "3. Philadelphia Eagles",
            "WC6": "4. Carolina Panthers",
            "D1": "1. Denver Broncos",
            "D2": "5. Houston Texans",
            "D3": "1. Seattle Seahawks",
            "D4": "3. Philadelphia Eagles",
            "AFC": "2. New England Patriots",
            "NFC": "3. Philadelphia Eagles",
            "PB": "AFC",
            "SB": "2. New England Patriots",
        }

    def test_perfect_score_and_complete_status(self) -> None:
        scoring_with_pb = {"wc": 1, "div": 2, "conf": 4, "pro": 1, "sb": 6}
        self.assertEqual(
            bracket.count_completed_games(SAMPLE_COMPLETE_RESULTS, SAMPLE_SEEDS), 14
        )
        standings = bracket.score_entries(
            [self.partial_entry, self.perfect_entry],
            SAMPLE_COMPLETE_RESULTS,
            scoring_with_pb,
            SAMPLE_SEEDS,
        )
        # Max points: 6*1 + 4*2 + 2*4 + 1*1 + 1*6 = 29
        self.assertEqual(standings[0]["Name"], "Alice")
        self.assertEqual(standings[0]["Total"], 29)
        self.assertEqual(standings[0]["Max Possible"], 29)
        self.assertEqual(standings[0]["Status"], "🏆 Champion")

        self.assertEqual(standings[1]["Name"], "Bob")
        self.assertEqual(standings[1]["Total"], 9)
        self.assertEqual(standings[1]["Max Possible"], 9)
        self.assertEqual(standings[1]["Status"], "Finished")

    def test_eliminated_teams_and_max_possible_mid_playoffs(self) -> None:
        pre_sb_results = {
            "AFC": {"wc": ["NE", "BUF", "HOU"], "div": ["DEN", "NE"], "conf": "NE"},
            "NFC": {"wc": ["CHI", "SF", "LAR"], "div": ["SEA", "LAR"], "conf": "SEA"},
            "pro_bowl": "NFC",
            "super_bowl": None,
        }
        eliminated = bracket.get_eliminated_teams(pre_sb_results, SAMPLE_SEEDS)
        # 12 teams eliminated, only NE and SEA still alive
        self.assertEqual(len(eliminated), 12)
        self.assertNotIn("2. New England Patriots", eliminated)
        self.assertNotIn("1. Seattle Seahawks", eliminated)
        self.assertIn("1. Denver Broncos", eliminated)
        self.assertIn("5. Los Angeles Rams", eliminated)

        standings = bracket.score_entries(
            [self.perfect_entry, self.partial_entry],
            pre_sb_results,
            {"wc": 1, "div": 2, "conf": 4, "pro": 1, "sb": 6},
            SAMPLE_SEEDS,
        )
        by_name = {r["Name"]: r for r in standings}
        # Alice has 23 now, SB pending (+6 -> 29)
        self.assertEqual(by_name["Alice"]["Total"], 23)
        self.assertEqual(by_name["Alice"]["Max Possible"], 29)
        self.assertEqual(by_name["Alice"]["Status"], "Leader")
        # Bob has 9 now, SB pending (+6 -> 15), which is < 23 so Eliminated!
        self.assertEqual(by_name["Bob"]["Total"], 9)
        self.assertEqual(by_name["Bob"]["Max Possible"], 15)
        self.assertEqual(by_name["Bob"]["Status"], "Eliminated")

    def test_evaluate_pick_status_colors(self) -> None:
        pre_sb_results = {
            "AFC": {"wc": ["NE", "BUF", "HOU"], "div": ["DEN", "NE"], "conf": "NE"},
            "NFC": {"wc": ["CHI", "SF", "LAR"], "div": ["SEA", "LAR"], "conf": "SEA"},
            "pro_bowl": "NFC",
            "super_bowl": None,
        }
        self.assertEqual(
            bracket.evaluate_pick_status("WC1", "2. New England Patriots", pre_sb_results, SAMPLE_SEEDS),
            "correct",
        )
        self.assertEqual(
            bracket.evaluate_pick_status("WC2", "3. Jacksonville Jaguars", pre_sb_results, SAMPLE_SEEDS),
            "wrong",
        )
        self.assertEqual(
            bracket.evaluate_pick_status("SB", "1. Seattle Seahawks", pre_sb_results, SAMPLE_SEEDS),
            "pending",
        )
        self.assertEqual(
            bracket.evaluate_pick_status("SB", "3. Philadelphia Eagles", pre_sb_results, SAMPLE_SEEDS),
            "wrong",
        )
        self.assertEqual(
            bracket.evaluate_pick_status("SB", "", pre_sb_results, SAMPLE_SEEDS),
            "empty",
        )

    def test_simulation_before_super_bowl(self) -> None:
        pre_sb_results = {
            "AFC": {"wc": ["NE", "BUF", "HOU"], "div": ["DEN", "NE"], "conf": "NE"},
            "NFC": {"wc": ["CHI", "SF", "LAR"], "div": ["SEA", "LAR"], "conf": "SEA"},
            "pro_bowl": "NFC",
            "super_bowl": None,
        }
        sim_pats_win = {**pre_sb_results, "super_bowl": "2. New England Patriots"}
        rows = bracket.score_simulated_entries(
            [self.perfect_entry, self.partial_entry],
            pre_sb_results,
            sim_pats_win,
            {"wc": 1, "div": 2, "conf": 4, "pro": 1, "sb": 6},
            SAMPLE_SEEDS,
        )
        by_name = {r["Name"]: r for r in rows}
        self.assertEqual(by_name["Alice"]["Current Total"], 23)
        self.assertEqual(by_name["Alice"]["Simulated Total"], 23)
        self.assertEqual(by_name["Alice"]["Gain"], 0)
        self.assertEqual(by_name["Bob"]["Current Total"], 9)
        self.assertEqual(by_name["Bob"]["Simulated Total"], 15)
        self.assertEqual(by_name["Bob"]["Gain"], 6)

    def test_pick_popularity(self) -> None:
        pop = bracket.compute_pick_popularity(
            [self.perfect_entry, self.partial_entry, self.perfect_entry],
            ["SB"],
        )
        self.assertEqual(pop[0]["Pick"], "1. Seattle Seahawks")
        self.assertEqual(pop[0]["Count"], 2)
        self.assertEqual(pop[0]["Pct"], 66.7)
        self.assertEqual(pop[1]["Pick"], "2. New England Patriots")
        self.assertEqual(pop[1]["Count"], 1)
        self.assertEqual(pop[1]["Pct"], 33.3)

    def test_unknown_or_unseeded_team_raises(self) -> None:
        with self.assertRaises(ValueError):
            bracket.slug_to_seed_label("KC", SAMPLE_SEEDS)
        with self.assertRaises(ValueError):
            bracket.slug_to_seed_label("NOT_A_TEAM", SAMPLE_SEEDS)


class TestSubmissionValidationDuplicatesAndRows(unittest.TestCase):
    def test_find_duplicate_name_case_insensitive(self) -> None:
        entries = [{"Name": "Erin C"}, {"Name": "Matt"}]
        self.assertEqual(bracket.find_duplicate_name("  erin c ", entries), "Erin C")
        self.assertIsNone(bracket.find_duplicate_name("Alex", entries))
        self.assertIsNone(bracket.find_duplicate_name("   ", entries))

    def test_validate_submission_catches_missing_fields(self) -> None:
        # 2027 (no Pro Bowl): 13 picks required + name = 14 fields total; 1 supplied -> 13 errors
        errors_no_pb = bracket.validate_submission(
            "  ", {"WC1": "2. New England Patriots"}, season.SCORING
        )
        self.assertIn("Please enter your name.", errors_no_pb)
        self.assertEqual(len(errors_no_pb), 13)
        self.assertFalse(any("Pro Bowl" in e for e in errors_no_pb))

        # Historical season with Pro Bowl: 14 picks required + name
        scoring_with_pb = {"wc": 1, "div": 2, "conf": 4, "pro": 1, "sb": 6}
        errors_with_pb = bracket.validate_submission(
            "  ", {"WC1": "2. New England Patriots"}, scoring_with_pb
        )
        self.assertEqual(len(errors_with_pb), 14)

        # Complete 2027 bracket without PB passes validation
        complete_2027_picks = {
            key: f"pick_{key}"
            for key, _ in bracket.REQUIRED_PICK_FIELDS
            if key != bracket.PRO_BOWL_COLUMN
        }
        self.assertEqual(
            bracket.validate_submission("Eric", complete_2027_picks, season.SCORING),
            [],
        )

    def test_build_submission_row_respects_sheet_headers(self) -> None:
        picks = {key: f"pick_{key}" for key, _ in bracket.REQUIRED_PICK_FIELDS}
        scoring_with_pb = {"wc": 1, "div": 2, "conf": 4, "pro": 1, "sb": 6}

        headers_afc_first = [
            "Name", "WC1", "WC2", "WC3", "WC4", "WC5", "WC6",
            "D1", "D2", "D3", "D4", "AFC", "NFC", "PB", "SB",
        ]
        row = bracket.build_submission_row(" Erin ", picks, headers=headers_afc_first)
        self.assertEqual(row[0], "Erin")
        self.assertEqual(row[11], "pick_AFC")
        self.assertEqual(row[12], "pick_NFC")

        default_row_with_pb = bracket.build_submission_row(
            "Erin", picks, scoring=scoring_with_pb
        )
        self.assertEqual(len(default_row_with_pb), 15)
        self.assertEqual(default_row_with_pb[11], "pick_NFC")
        self.assertEqual(default_row_with_pb[12], "pick_AFC")

        default_row_no_pb = bracket.build_submission_row(
            "Erin", picks, scoring=season.SCORING
        )
        self.assertEqual(len(default_row_no_pb), 14)
        self.assertNotIn("pick_PB", default_row_no_pb)


if __name__ == "__main__":
    unittest.main()

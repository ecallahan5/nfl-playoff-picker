"""Unit tests for lookups, season configuration, and bracket logic."""

from __future__ import annotations

import unittest

import bracket
import lookups
import season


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


class TestBracketReseeding(unittest.TestCase):
    def test_wild_card_matchups(self) -> None:
        afc_wc = bracket.get_wild_card_matchups("AFC")
        self.assertEqual(
            afc_wc,
            [
                ("7. Los Angeles Chargers", "2. New England Patriots"),
                ("6. Buffalo Bills", "3. Jacksonville Jaguars"),
                ("5. Houston Texans", "4. Pittsburgh Steelers"),
            ],
        )

    def test_divisional_reseeding_top_seed_hosts_lowest_remaining(self) -> None:
        # 2026 AFC WC winners: 2. NE, 6. BUF, 5. HOU -> 1. DEN hosts 6. BUF; 2. NE hosts 5. HOU
        div = bracket.get_divisional_matchups(
            "AFC",
            ["2. New England Patriots", "6. Buffalo Bills", "5. Houston Texans"],
        )
        self.assertEqual(
            div,
            [
                ("6. Buffalo Bills", "1. Denver Broncos"),
                ("5. Houston Texans", "2. New England Patriots"),
            ],
        )

    def test_divisional_reseeding_with_7_seed_upset(self) -> None:
        # If 7, 3, 4 win -> 1 hosts 7; 3 hosts 4
        div = bracket.get_divisional_matchups(
            "NFC",
            ["7. Green Bay Packers", "3. Philadelphia Eagles", "4. Carolina Panthers"],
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
            bracket.get_divisional_matchups("AFC", ["2. New England Patriots", None, "5. Houston Texans"])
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


class TestScoringAndSimulation(unittest.TestCase):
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
            "WC1": " 2. New England Patriots ",  # extra whitespace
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

    def test_perfect_score_2026_results(self) -> None:
        self.assertTrue(bracket.is_season_complete(season.RESULTS))
        standings = bracket.score_entries(
            [self.partial_entry, self.perfect_entry],
            season.RESULTS,
            season.SCORING,
        )
        # Max points: 6*1 + 4*2 + 2*4 + 1*1 + 1*6 = 29
        self.assertEqual(standings[0]["Name"], "Alice")
        self.assertEqual(standings[0]["Total"], 29)
        self.assertEqual(standings[0]["WC"], 6)
        self.assertEqual(standings[0]["Div"], 8)
        self.assertEqual(standings[0]["Conf"], 8)
        self.assertEqual(standings[0]["PB"], 1)
        self.assertEqual(standings[0]["SB"], 6)

        # Bob: 1 WC (1) + 2 Div (4) + 1 Conf (4) + 0 PB + 0 SB = 9
        self.assertEqual(standings[1]["Name"], "Bob")
        self.assertEqual(standings[1]["Total"], 9)

    def test_simulation_before_super_bowl(self) -> None:
        pre_sb_results = {
            "AFC": {"wc": ["NE", "BUF", "HOU"], "div": ["DEN", "NE"], "conf": "NE"},
            "NFC": {"wc": ["CHI", "SF", "LAR"], "div": ["SEA", "LAR"], "conf": "SEA"},
            "pro_bowl": "NFC",
            "super_bowl": None,
        }
        self.assertFalse(bracket.is_season_complete(pre_sb_results))

        # Simulate Patriots winning Super Bowl LX -> Bob gains 6, Alice gains 0
        sim_pats_win = {**pre_sb_results, "super_bowl": "2. New England Patriots"}
        rows = bracket.score_simulated_entries(
            [self.perfect_entry, self.partial_entry],
            pre_sb_results,
            sim_pats_win,
        )
        by_name = {r["Name"]: r for r in rows}
        self.assertEqual(by_name["Alice"]["Current Total"], 23)
        self.assertEqual(by_name["Alice"]["Simulated Total"], 23)
        self.assertEqual(by_name["Alice"]["Gain"], 0)
        self.assertEqual(by_name["Bob"]["Current Total"], 9)
        self.assertEqual(by_name["Bob"]["Simulated Total"], 15)
        self.assertEqual(by_name["Bob"]["Gain"], 6)

    def test_unknown_or_unseeded_team_raises(self) -> None:
        with self.assertRaises(ValueError):
            bracket.slug_to_seed_label("KC")  # not seeded in 2026
        with self.assertRaises(ValueError):
            bracket.slug_to_seed_label("NOT_A_TEAM")


class TestSubmissionValidationAndRows(unittest.TestCase):
    def test_validate_submission_catches_missing_fields(self) -> None:
        errors = bracket.validate_submission("  ", {"WC1": "2. New England Patriots"})
        self.assertIn("Please enter your name.", errors)
        self.assertEqual(len(errors), 14)  # missing name + 13 missing picks

    def test_build_submission_row_respects_sheet_headers(self) -> None:
        picks = {key: f"pick_{key}" for key, _ in bracket.REQUIRED_PICK_FIELDS}

        # Sheet with AFC before NFC
        headers_afc_first = [
            "Name", "WC1", "WC2", "WC3", "WC4", "WC5", "WC6",
            "D1", "D2", "D3", "D4", "AFC", "NFC", "PB", "SB",
        ]
        row = bracket.build_submission_row(" Erin ", picks, headers=headers_afc_first)
        self.assertEqual(row[0], "Erin")
        self.assertEqual(row[11], "pick_AFC")
        self.assertEqual(row[12], "pick_NFC")

        # Fallback preserves historical NFC-before-AFC order
        default_row = bracket.build_submission_row("Erin", picks)
        self.assertEqual(default_row[11], "pick_NFC")
        self.assertEqual(default_row[12], "pick_AFC")


if __name__ == "__main__":
    unittest.main()

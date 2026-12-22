"""Unit tests for archived 2021-2025 CSV seasons and 2006-2026 All-Time History."""

from __future__ import annotations

import csv
import unittest
from pathlib import Path

import bracket
import history
import season

REPO_ROOT = Path(__file__).resolve().parent.parent


class TestArchivedCSVSeasons(unittest.TestCase):
    EXPECTED_WINNERS = {
        2025: ("Erik Montenegro", 24),
        2024: ("Sean Quinn", 15),
        2023: ("Danielle Callahan", 19),
        2022: ("Matt Libera", 18),
        2021: ("Matt Pragel", 24),
    }

    def test_all_csv_archives_load_and_score_accurately(self) -> None:
        for year, (expected_winner, expected_score) in self.EXPECTED_WINNERS.items():
            cfg = season.get_season(year)
            csv_path = REPO_ROOT / cfg["csv_path"]
            self.assertTrue(csv_path.exists(), f"Missing {csv_path}")

            with csv_path.open(newline="", encoding="utf-8") as f:
                entries = list(csv.DictReader(f))

            self.assertGreaterEqual(len(entries), 15)
            self.assertTrue(
                bracket.is_season_complete(cfg["results"], cfg["seeds"], cfg["scoring"])
            )

            scored = bracket.score_entries(
                entries, cfg["results"], cfg["scoring"], cfg["seeds"]
            )
            top_score = scored[0]["Total"]
            top_names = [r["Name"] for r in scored if r["Total"] == top_score]
            self.assertEqual(top_score, expected_score, f"Wrong top score for {year}")
            self.assertIn(expected_winner, top_names, f"Missing winner {expected_winner} in {year}")

    def test_2021_has_13_games_without_pro_bowl(self) -> None:
        cfg = season.get_season(2021)
        self.assertEqual(bracket.total_games(cfg["scoring"]), 13)
        self.assertEqual(bracket.count_completed_games(cfg["results"], cfg["seeds"]), 13)


class TestAllTimeHistory(unittest.TestCase):
    def setUp(self) -> None:
        self.data = history.load_all_time_history()

    def test_covers_all_21_seasons_2006_to_2026(self) -> None:
        self.assertEqual(self.data["years"], list(range(2006, 2027)))
        champs = history.build_champions_by_year(self.data, include_samples=False)
        self.assertEqual(len(champs), 21)
        by_year = {r["Year"]: r for r in champs}
        self.assertEqual(by_year[2026]["Champion(s)"], "Eric Leibensperger")
        self.assertEqual(by_year[2026]["Winning Score"], 24)
        self.assertEqual(by_year[2025]["Champion(s)"], "Erik Montenegro")
        self.assertEqual(by_year[2023]["Champion(s)"], "Danielle Callahan")
        self.assertEqual(by_year[2022]["Champion(s)"], "Matt Libera")
        self.assertEqual(by_year[2021]["Champion(s)"], "Matt Pragel")
        self.assertEqual(by_year[2020]["Champion(s)"], "Greg Lewandowski")
        self.assertEqual(by_year[2019]["Champion(s)"], "Eric Callahan")

    def test_career_leaderboard_and_single_season_record(self) -> None:
        lb = history.build_career_leaderboard(self.data, min_entries=1, include_samples=False)
        self.assertEqual(lb[0]["Player"], "Eric Leibensperger")
        self.assertEqual(lb[0]["Total Points"], 240)
        self.assertEqual(lb[0]["Entries"], 21)

        best = max(lb, key=lambda r: (r["Best Score"], r["Best Year"]))
        self.assertEqual(best["Player"], "Bob Engle")
        self.assertEqual(best["Best Score"], 26)
        self.assertEqual(best["Best Year"], 2012)

        # Samples excluded when include_samples=False
        self.assertFalse(any(r["Player"] == "Samples" for r in lb))

    def test_regional_summary_and_player_trend(self) -> None:
        regions = history.build_regional_summary(self.data, include_samples=False)
        region_names = {r["Region"] for r in regions}
        self.assertIn("Ithaca and Friends", region_names)
        self.assertIn("Caltech", region_names)
        self.assertIn("Rochester and Elsewhere", region_names)

        trend = history.build_player_trend(self.data, "Eric Callahan")
        self.assertEqual(len(trend), 21)
        self.assertEqual(trend[0]["Year"], 2006)
        self.assertEqual(trend[-1]["Year"], 2026)

        grid = history.build_year_grid(self.data, include_samples=False)
        self.assertEqual(grid[0]["Player"], "Eric Leibensperger")
        self.assertEqual(grid[0]["2026"], 24)


if __name__ == "__main__":
    unittest.main()

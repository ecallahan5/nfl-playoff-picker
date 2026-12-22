"""Central configuration for the current NFL playoff season and archived seasons.

Update the active season constants each year (year, Super Bowl name/logo,
worksheet tab, seeds, ENTRIES_OPEN) and after each playoff game (RESULTS) to
drive bracket submission, live standings, the bracket viewer, and the scenario
simulator.
"""

from __future__ import annotations

from typing import Any

SEASON_YEAR: int = 2027
SUPER_BOWL_NAME: str = "Super Bowl LXI"
SUPER_BOWL_LOGO: str = (
    "https://upload.wikimedia.org/wikipedia/en/e/ed/Super_Bowl_LXI_Logo.svg"
)

# Google Sheet worksheet tab for this season (auto-created with headers if missing).
# Set to None to use the first tab in the spreadsheet.
WORKSHEET_NAME: str | None = "2027"

ENTRIES_OPEN: bool = False
CLOSED_MESSAGE: str = (
    "Entries aren't open yet! Check back once the 2026 NFL regular season "
    "wraps up and final playoff seeding is locked."
)

# Points awarded per correct pick in each round (Pro Bowl eliminated starting 2027)
SCORING: dict[str, int] = {
    "wc": 1,
    "div": 2,
    "conf": 4,
    "pro": 0,
    "sb": 6,
}

# Playoff seeds (1-7) for each conference using team slugs from lookups.py.
# Currently populated with projected standings after Week 15 of the 2026 season
# (update once Week 18 finalizes seeding).
SEEDS: dict[str, dict[int, str]] = {
    "AFC": {
        1: "BUF",
        2: "DEN",
        3: "JAX",
        4: "CIN",
        5: "KC",
        6: "PIT",
        7: "NE",
    },
    "NFC": {
        1: "SF",
        2: "CHI",
        3: "NYG",
        4: "CAR",
        5: "DET",
        6: "MIN",
        7: "SEA",
    },
}

# Actual completed playoff results (update as games finish).
# Use team slugs (e.g., "BUF", "SF") for NFL teams and "AFC"/"NFC" for Pro Bowl.
# Leave lists empty or values as None while games are undecided.
RESULTS: dict[str, Any] = {
    "AFC": {
        "wc": [],
        "div": [],
        "conf": None,
    },
    "NFC": {
        "wc": [],
        "div": [],
        "conf": None,
    },
    "pro_bowl": None,
    "super_bowl": None,
}

# Past 14-team playoff seasons (2021-2026).
# 2026 loads from tab 0 of the live Google Sheet; 2021-2025 load from archive/*.csv.
ARCHIVED_SEASONS: dict[int, dict[str, Any]] = {
    2026: {
        "year": 2026,
        "super_bowl_name": "Super Bowl LX",
        "super_bowl_logo": (
            "https://pbs.twimg.com/media/Gib0Wz0XEAAow6H?format=jpg&name=large"
        ),
        "worksheet_name": None,
        "csv_path": None,
        "entries_open": False,
        "scoring": {"wc": 1, "div": 2, "conf": 4, "pro": 1, "sb": 6},
        "seeds": {
            "AFC": {1: "DEN", 2: "NE", 3: "JAX", 4: "PIT", 5: "HOU", 6: "BUF", 7: "LAC"},
            "NFC": {1: "SEA", 2: "CHI", 3: "PHI", 4: "CAR", 5: "LAR", 6: "SF", 7: "GB"},
        },
        "results": {
            "AFC": {"wc": ["NE", "BUF", "HOU"], "div": ["DEN", "NE"], "conf": "NE"},
            "NFC": {"wc": ["CHI", "SF", "LAR"], "div": ["SEA", "LAR"], "conf": "SEA"},
            "pro_bowl": "NFC",
            "super_bowl": "SEA",
        },
    },
    2025: {
        "year": 2025,
        "super_bowl_name": "Super Bowl LIX",
        "super_bowl_logo": None,
        "worksheet_name": None,
        "csv_path": "archive/2025.csv",
        "entries_open": False,
        "scoring": {"wc": 1, "div": 2, "conf": 4, "pro": 1, "sb": 6},
        "seeds": {
            "AFC": {1: "KC", 2: "BUF", 3: "BAL", 4: "HOU", 5: "LAC", 6: "PIT", 7: "DEN"},
            "NFC": {1: "DET", 2: "PHI", 3: "TB", 4: "LAR", 5: "MIN", 6: "WAS", 7: "GB"},
        },
        "results": {
            "AFC": {"wc": ["BUF", "BAL", "HOU"], "div": ["KC", "BUF"], "conf": "KC"},
            "NFC": {"wc": ["PHI", "WAS", "LAR"], "div": ["WAS", "PHI"], "conf": "PHI"},
            "pro_bowl": "NFC",
            "super_bowl": "PHI",
        },
    },
    2024: {
        "year": 2024,
        "super_bowl_name": "Super Bowl LVIII",
        "super_bowl_logo": None,
        "worksheet_name": None,
        "csv_path": "archive/2024.csv",
        "entries_open": False,
        "scoring": {"wc": 1, "div": 2, "conf": 4, "pro": 1, "sb": 6},
        "seeds": {
            "AFC": {1: "BAL", 2: "BUF", 3: "KC", 4: "HOU", 5: "CLE", 6: "MIA", 7: "PIT"},
            "NFC": {1: "SF", 2: "DAL", 3: "DET", 4: "TB", 5: "PHI", 6: "LAR", 7: "GB"},
        },
        "results": {
            "AFC": {"wc": ["BUF", "KC", "HOU"], "div": ["BAL", "KC"], "conf": "KC"},
            "NFC": {"wc": ["GB", "DET", "TB"], "div": ["SF", "DET"], "conf": "SF"},
            "pro_bowl": "NFC",
            "super_bowl": "KC",
        },
    },
    2023: {
        "year": 2023,
        "super_bowl_name": "Super Bowl LVII",
        "super_bowl_logo": None,
        "worksheet_name": None,
        "csv_path": "archive/2023.csv",
        "entries_open": False,
        "scoring": {"wc": 1, "div": 2, "conf": 4, "pro": 1, "sb": 6},
        "seeds": {
            "AFC": {1: "KC", 2: "BUF", 3: "CIN", 4: "JAX", 5: "LAC", 6: "BAL", 7: "MIA"},
            "NFC": {1: "PHI", 2: "SF", 3: "MIN", 4: "TB", 5: "DAL", 6: "NYG", 7: "SEA"},
        },
        "results": {
            "AFC": {"wc": ["BUF", "CIN", "JAX"], "div": ["KC", "CIN"], "conf": "KC"},
            "NFC": {"wc": ["SF", "NYG", "DAL"], "div": ["PHI", "SF"], "conf": "PHI"},
            "pro_bowl": "NFC",
            "super_bowl": "KC",
        },
    },
    2022: {
        "year": 2022,
        "super_bowl_name": "Super Bowl LVI",
        "super_bowl_logo": None,
        "worksheet_name": None,
        "csv_path": "archive/2022.csv",
        "entries_open": False,
        "scoring": {"wc": 1, "div": 2, "conf": 4, "pro": 1, "sb": 6},
        "seeds": {
            "AFC": {1: "TEN", 2: "KC", 3: "BUF", 4: "CIN", 5: "LV", 6: "NE", 7: "PIT"},
            "NFC": {1: "GB", 2: "TB", 3: "DAL", 4: "LAR", 5: "ARI", 6: "SF", 7: "PHI"},
        },
        "results": {
            "AFC": {"wc": ["KC", "BUF", "CIN"], "div": ["CIN", "KC"], "conf": "CIN"},
            "NFC": {"wc": ["TB", "SF", "LAR"], "div": ["SF", "LAR"], "conf": "LAR"},
            "pro_bowl": "AFC",
            "super_bowl": "LAR",
        },
    },
    2021: {
        "year": 2021,
        "super_bowl_name": "Super Bowl LV",
        "super_bowl_logo": None,
        "worksheet_name": None,
        "csv_path": "archive/2021.csv",
        "entries_open": False,
        # No Pro Bowl was played in the 2020-21 season
        "scoring": {"wc": 1, "div": 2, "conf": 4, "pro": 0, "sb": 6},
        "seeds": {
            "AFC": {1: "KC", 2: "BUF", 3: "PIT", 4: "TEN", 5: "BAL", 6: "CLE", 7: "IND"},
            "NFC": {1: "GB", 2: "NO", 3: "SEA", 4: "WAS", 5: "TB", 6: "LAR", 7: "CHI"},
        },
        "results": {
            "AFC": {"wc": ["BUF", "CLE", "BAL"], "div": ["KC", "BUF"], "conf": "KC"},
            "NFC": {"wc": ["NO", "LAR", "TB"], "div": ["GB", "TB"], "conf": "TB"},
            "pro_bowl": None,
            "super_bowl": "TB",
        },
    },
}


def get_current_season() -> dict[str, Any]:
    """Return the active season configuration as a normalized dictionary."""
    return {
        "year": SEASON_YEAR,
        "super_bowl_name": SUPER_BOWL_NAME,
        "super_bowl_logo": SUPER_BOWL_LOGO,
        "worksheet_name": WORKSHEET_NAME,
        "csv_path": None,
        "entries_open": ENTRIES_OPEN,
        "scoring": SCORING,
        "seeds": SEEDS,
        "results": RESULTS,
    }


def get_all_seasons() -> dict[int, dict[str, Any]]:
    """Return all seasons (active + archived), ordered newest first."""
    seasons: dict[int, dict[str, Any]] = {SEASON_YEAR: get_current_season()}
    for year in sorted(ARCHIVED_SEASONS.keys(), reverse=True):
        if year not in seasons:
            seasons[year] = ARCHIVED_SEASONS[year]
    return seasons


def get_season(year: int | None = None) -> dict[str, Any]:
    """Return the configuration dict for a given season year (defaults to current)."""
    if year is None or year == SEASON_YEAR:
        return get_current_season()
    if year in ARCHIVED_SEASONS:
        return ARCHIVED_SEASONS[year]
    raise KeyError(f"Unknown season year: {year!r}")

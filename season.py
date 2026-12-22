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

# Points awarded per correct pick in each round
SCORING: dict[str, int] = {
    "wc": 1,
    "div": 2,
    "conf": 4,
    "pro": 1,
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

# Past seasons archived in the same Google Sheet.
# worksheet_name=None reads the original first worksheet tab (index 0).
ARCHIVED_SEASONS: dict[int, dict[str, Any]] = {
    2026: {
        "year": 2026,
        "super_bowl_name": "Super Bowl LX",
        "super_bowl_logo": (
            "https://pbs.twimg.com/media/Gib0Wz0XEAAow6H?format=jpg&name=large"
        ),
        "worksheet_name": None,
        "entries_open": False,
        "scoring": {"wc": 1, "div": 2, "conf": 4, "pro": 1, "sb": 6},
        "seeds": {
            "AFC": {
                1: "DEN",
                2: "NE",
                3: "JAX",
                4: "PIT",
                5: "HOU",
                6: "BUF",
                7: "LAC",
            },
            "NFC": {
                1: "SEA",
                2: "CHI",
                3: "PHI",
                4: "CAR",
                5: "LAR",
                6: "SF",
                7: "GB",
            },
        },
        "results": {
            "AFC": {
                "wc": ["NE", "BUF", "HOU"],
                "div": ["DEN", "NE"],
                "conf": "NE",
            },
            "NFC": {
                "wc": ["CHI", "SF", "LAR"],
                "div": ["SEA", "LAR"],
                "conf": "SEA",
            },
            "pro_bowl": "NFC",
            "super_bowl": "SEA",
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

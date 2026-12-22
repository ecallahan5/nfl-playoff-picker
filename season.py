"""Central configuration for the current NFL playoff season.

Update this single file each year (seeds, year, Super Bowl name, ENTRIES_OPEN)
and after each playoff game (RESULTS) to drive bracket submission, live
standings, and the scenario simulator.
"""

from __future__ import annotations

SEASON_YEAR: int = 2026
SUPER_BOWL_NAME: str = "Super Bowl LX"
ENTRIES_OPEN: bool = False

# Points awarded per correct pick in each round
SCORING: dict[str, int] = {
    "wc": 1,
    "div": 2,
    "conf": 4,
    "pro": 1,
    "sb": 6,
}

# Playoff seeds (1-7) for each conference using team slugs from lookups.py
SEEDS: dict[str, dict[int, str]] = {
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
}

# Actual completed playoff results (update as games finish).
# Use team slugs (e.g., "SEA", "NE") for NFL teams and "AFC"/"NFC" for Pro Bowl.
# Leave lists empty or values as None while games are undecided.
RESULTS: dict[str, object] = {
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
}

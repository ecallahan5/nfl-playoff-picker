"""Central configuration for the current NFL playoff season.

Update this single file each year (year, Super Bowl name/logo, worksheet tab,
seeds, ENTRIES_OPEN) and after each playoff game (RESULTS) to drive bracket
submission, live standings, and the scenario simulator.
"""

from __future__ import annotations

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
RESULTS: dict[str, object] = {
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

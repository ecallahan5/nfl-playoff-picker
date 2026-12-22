"""Pure-Python analytics for the 21-year (2006-2026) All-Time Playoff Bracket archive."""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parent
DEFAULT_HISTORY_PATH = _REPO_ROOT / "archive" / "all_time_history.json"


def _ordinal(n: int) -> str:
    if 11 <= (n % 100) <= 13:
        suffix = "th"
    else:
        suffix = {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
    return f"{n}{suffix}"


def load_all_time_history(path: str | Path | None = None) -> dict[str, Any]:
    """Load the archived 2006-2026 all-time score history JSON."""
    target = Path(path) if path is not None else DEFAULT_HISTORY_PATH
    return json.loads(target.read_text(encoding="utf-8"))


def _filter_players(
    players: list[dict[str, Any]],
    *,
    include_samples: bool,
) -> list[dict[str, Any]]:
    if include_samples:
        return players
    return [p for p in players if p.get("region") != "Sample Brackets"]


def build_champions_by_year(
    data: dict[str, Any],
    *,
    include_samples: bool = False,
) -> list[dict[str, Any]]:
    """Return year-by-year champions, winning score, pool average, and entry count (newest first)."""
    years: list[int] = list(data["years"])
    players = _filter_players(data["players"], include_samples=include_samples)
    first_year = min(years)

    rows: list[dict[str, Any]] = []
    for yr in sorted(years, reverse=True):
        yr_key = str(yr)
        yr_scores = [
            (p["name"], int(p["scores"][yr_key]))
            for p in players
            if yr_key in p["scores"]
        ]
        if not yr_scores:
            continue

        top_score = max(score for _, score in yr_scores)
        champs = sorted(name for name, score in yr_scores if score == top_score)
        avg_score = round(sum(score for _, score in yr_scores) / len(yr_scores), 2)
        edition = f"{_ordinal(yr - first_year + 1)} Annual"

        rows.append(
            {
                "Year": yr,
                "Edition": edition,
                "Champion(s)": ", ".join(champs),
                "Winning Score": top_score,
                "Pool Avg": avg_score,
                "Entries": len(yr_scores),
            }
        )
    return rows


def build_career_leaderboard(
    data: dict[str, Any],
    *,
    min_entries: int = 1,
    include_samples: bool = False,
) -> list[dict[str, Any]]:
    """Compute career totals, titles, averages, and best season per player."""
    players = _filter_players(data["players"], include_samples=include_samples)
    champions = build_champions_by_year(data, include_samples=include_samples)

    title_counts: dict[str, int] = defaultdict(int)
    for row in champions:
        for champ in row["Champion(s)"].split(", "):
            title_counts[champ] += 1

    rows: list[dict[str, Any]] = []
    for p in players:
        scores: dict[str, int] = p["scores"]
        entry_count = len(scores)
        if entry_count < min_entries:
            continue

        total_pts = sum(scores.values())
        avg_pts = round(total_pts / entry_count, 2)
        best_year, best_score = max(
            ((int(y), s) for y, s in scores.items()),
            key=lambda pair: (pair[1], pair[0]),
        )

        rows.append(
            {
                "Player": p["name"],
                "Region": p["region"],
                "Titles": title_counts[p["name"]],
                "Entries": entry_count,
                "Total Points": total_pts,
                "Pts / Entry": avg_pts,
                "Best Score": best_score,
                "Best Year": best_year,
            }
        )

    rows.sort(
        key=lambda r: (-r["Total Points"], -r["Pts / Entry"], r["Player"].lower())
    )
    return rows


def build_regional_summary(
    data: dict[str, Any],
    *,
    include_samples: bool = True,
) -> list[dict[str, Any]]:
    """Aggregate career points, entries, averages, and titles by regional group."""
    leaderboard = build_career_leaderboard(
        data,
        min_entries=1,
        include_samples=include_samples,
    )
    by_region: dict[str, dict[str, Any]] = {}
    for row in leaderboard:
        reg = row["Region"]
        bucket = by_region.setdefault(
            reg,
            {
                "Region": reg,
                "Players": 0,
                "Entries": 0,
                "Total Points": 0,
                "Titles": 0,
            },
        )
        bucket["Players"] += 1
        bucket["Entries"] += row["Entries"]
        bucket["Total Points"] += row["Total Points"]
        bucket["Titles"] += row["Titles"]

    summary = []
    for bucket in by_region.values():
        bucket["Pts / Entry"] = round(
            bucket["Total Points"] / bucket["Entries"], 2
        ) if bucket["Entries"] else 0.0
        summary.append(bucket)

    summary.sort(key=lambda r: (-r["Total Points"], r["Region"]))
    return summary


def build_player_trend(
    data: dict[str, Any],
    player_name: str,
    *,
    include_samples: bool = False,
) -> list[dict[str, Any]]:
    """Return year-by-year score vs. pool average for a single player."""
    years: list[int] = sorted(data["years"])
    pool_players = _filter_players(data["players"], include_samples=include_samples)
    target = next((p for p in data["players"] if p["name"] == player_name), None)
    if target is None:
        return []

    rows: list[dict[str, Any]] = []
    for yr in years:
        yr_key = str(yr)
        yr_vals = [int(p["scores"][yr_key]) for p in pool_players if yr_key in p["scores"]]
        pool_avg = round(sum(yr_vals) / len(yr_vals), 2) if yr_vals else None
        rows.append(
            {
                "Year": yr,
                player_name: target["scores"].get(yr_key),
                "Pool Avg": pool_avg,
            }
        )
    return rows


def build_year_grid(
    data: dict[str, Any],
    *,
    include_samples: bool = True,
) -> list[dict[str, Any]]:
    """Return a wide table of every player's score across all seasons."""
    years: list[int] = sorted(data["years"])
    players = _filter_players(data["players"], include_samples=include_samples)

    rows: list[dict[str, Any]] = []
    for p in players:
        scores = p["scores"]
        total = sum(scores.values())
        entries = len(scores)
        row: dict[str, Any] = {
            "Player": p["name"],
            "Region": p["region"],
            "Total": total,
            "Pts / Entry": round(total / entries, 2) if entries else 0.0,
        }
        for yr in years:
            row[str(yr)] = scores.get(str(yr))
        rows.append(row)

    rows.sort(key=lambda r: (-r["Total"], -r["Pts / Entry"], r["Player"].lower()))
    return rows

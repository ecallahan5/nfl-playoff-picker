"""Pure NFL playoff bracket, reseeding, scoring, and submission logic.

This module intentionally avoids Streamlit and Google Sheets dependencies so
all business rules can be tested directly with Python's standard unittest suite.
"""

from __future__ import annotations

from typing import Any

import lookups
import season

WC_COLUMNS = ("WC1", "WC2", "WC3", "WC4", "WC5", "WC6")
DIV_COLUMNS = ("D1", "D2", "D3", "D4")
CONF_COLUMNS = ("AFC", "NFC")
PRO_BOWL_COLUMN = "PB"
SUPER_BOWL_COLUMN = "SB"

REQUIRED_PICK_FIELDS = (
    ("WC1", "AFC Wild Card 1"),
    ("WC2", "AFC Wild Card 2"),
    ("WC3", "AFC Wild Card 3"),
    ("WC4", "NFC Wild Card 1"),
    ("WC5", "NFC Wild Card 2"),
    ("WC6", "NFC Wild Card 3"),
    ("D1", "AFC Divisional 1"),
    ("D2", "AFC Divisional 2"),
    ("D3", "NFC Divisional 1"),
    ("D4", "NFC Divisional 2"),
    ("AFC", "AFC Champion"),
    ("NFC", "NFC Champion"),
    ("PB", "Pro Bowl Winner"),
    ("SB", "Super Bowl Winner"),
)

# Matches the historical Submit_an_Entry.py column order as a safe fallback
# when sheet headers are unavailable.
DEFAULT_SUBMISSION_HEADERS = (
    "Name",
    "WC1",
    "WC2",
    "WC3",
    "WC4",
    "WC5",
    "WC6",
    "D1",
    "D2",
    "D3",
    "D4",
    "NFC",
    "AFC",
    "PB",
    "SB",
)


def _clean_str(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


def _seed_sort_key(label: str) -> tuple[int, str]:
    seed, name = lookups.parse_seed_label(label)
    return (seed if seed is not None else 99, name)


def seed_label(
    conf: str,
    seed: int,
    seeds: dict[str, dict[int, str]] | None = None,
) -> str:
    """Return the formatted label (e.g. '1. Seattle Seahawks') for a conference seed."""
    seed_map = seeds if seeds is not None else season.SEEDS
    slug = seed_map[conf][seed]
    return lookups.format_seed_label(seed, slug)


def slug_to_seed_label(
    slug_or_label: str | None,
    seeds: dict[str, dict[int, str]] | None = None,
) -> str | None:
    """Resolve a team slug or formatted label into the current season's seeded label."""
    cleaned = _clean_str(slug_or_label)
    if not cleaned:
        return None

    seed_map = seeds if seeds is not None else season.SEEDS
    seed_num, _ = lookups.parse_seed_label(cleaned)
    if seed_num is not None:
        return cleaned

    slug = lookups.get_slug_from_label(cleaned)
    if slug is None:
        raise ValueError(f"Unknown team identifier: {slug_or_label!r}")

    for conf_seeds in seed_map.values():
        for num, team_slug in conf_seeds.items():
            if team_slug.upper() == slug:
                return lookups.format_seed_label(num, slug)

    raise ValueError(f"Team {slug!r} is not seeded in the current playoff bracket.")


def get_wild_card_matchups(
    conf: str,
    seeds: dict[str, dict[int, str]] | None = None,
) -> list[tuple[str, str]]:
    """Return the 3 Wild Card matchups (away, home) for a conference: 7v2, 6v3, 5v4."""
    return [
        (seed_label(conf, 7, seeds), seed_label(conf, 2, seeds)),
        (seed_label(conf, 6, seeds), seed_label(conf, 3, seeds)),
        (seed_label(conf, 5, seeds), seed_label(conf, 4, seeds)),
    ]


def get_divisional_matchups(
    conf: str,
    wc_winners: list[str | None],
    seeds: dict[str, dict[int, str]] | None = None,
) -> list[tuple[str, str]] | None:
    """Return the 2 reseeded Divisional matchups (away, home), or None if incomplete."""
    cleaned = [_clean_str(w) for w in wc_winners if _clean_str(w)]
    if len(cleaned) != 3 or len(set(cleaned)) != 3:
        return None

    teams = [seed_label(conf, 1, seeds), *cleaned]
    teams.sort(key=_seed_sort_key)
    # #1 hosts the lowest remaining seed (index 3); middle two seeds play each other
    return [
        (teams[3], teams[0]),
        (teams[2], teams[1]),
    ]


def get_conference_matchup(
    div_winners: list[str | None],
) -> tuple[str, str] | None:
    """Return the Conference Championship matchup (away, home), or None if incomplete."""
    cleaned = [_clean_str(w) for w in div_winners if _clean_str(w)]
    if len(cleaned) != 2 or len(set(cleaned)) != 2:
        return None

    teams = sorted(cleaned, key=_seed_sort_key)
    return (teams[1], teams[0])


def get_super_bowl_matchup(
    afc_champ: str | None,
    nfc_champ: str | None,
) -> tuple[str, str] | None:
    """Return the Super Bowl matchup (AFC champ, NFC champ), or None if incomplete."""
    afc = _clean_str(afc_champ)
    nfc = _clean_str(nfc_champ)
    if not afc or not nfc:
        return None
    return (afc, nfc)


def find_decided_winner(
    matchup: tuple[str, str],
    decided_labels: set[str],
) -> str | None:
    """Return the winning team from `matchup` if present in `decided_labels`."""
    for team in matchup:
        if team in decided_labels:
            return team
    return None


def get_decided_conference_winners(
    results: dict[str, Any],
    conf: str,
    round_name: str,
    seeds: dict[str, dict[int, str]] | None = None,
) -> set[str]:
    """Return a set of resolved seeded labels for one conference and round ('wc', 'div', 'conf')."""
    conf_data = results.get(conf, {})
    raw = conf_data.get(round_name)
    if not raw:
        return set()
    items = [raw] if isinstance(raw, str) else list(raw)
    resolved = [slug_to_seed_label(item, seeds) for item in items]
    return {label for label in resolved if label}


def normalize_results(
    results: dict[str, Any],
    seeds: dict[str, dict[int, str]] | None = None,
) -> dict[str, set[str]]:
    """Convert structured season RESULTS into per-round sets of formatted winner labels."""
    wc: set[str] = set()
    div: set[str] = set()
    conf: set[str] = set()

    for conference in ("AFC", "NFC"):
        wc |= get_decided_conference_winners(results, conference, "wc", seeds)
        div |= get_decided_conference_winners(results, conference, "div", seeds)
        conf |= get_decided_conference_winners(results, conference, "conf", seeds)

    pro_raw = _clean_str(results.get("pro_bowl")).upper()
    pro = {pro_raw} if pro_raw in ("AFC", "NFC") else set()

    sb_label = slug_to_seed_label(results.get("super_bowl"), seeds)
    sb = {sb_label} if sb_label else set()

    return {
        "wc": wc,
        "div": div,
        "conf": conf,
        "pro": pro,
        "sb": sb,
    }


def is_season_complete(
    results: dict[str, Any],
    seeds: dict[str, dict[int, str]] | None = None,
) -> bool:
    """Return True when every playoff game (including Pro Bowl and Super Bowl) has a winner."""
    norm = normalize_results(results, seeds)
    return (
        len(norm["wc"]) == 6
        and len(norm["div"]) == 4
        and len(norm["conf"]) == 2
        and len(norm["pro"]) == 1
        and len(norm["sb"]) == 1
    )


def score_entry(
    entry: dict[str, Any],
    normalized_results: dict[str, set[str]],
    scoring: dict[str, int] | None = None,
) -> dict[str, Any]:
    """Score a single bracket entry dict against normalized round winner sets."""
    mult = scoring if scoring is not None else season.SCORING

    wc_pts = sum(
        mult["wc"]
        for col in WC_COLUMNS
        if _clean_str(entry.get(col)) in normalized_results["wc"]
    )
    div_pts = sum(
        mult["div"]
        for col in DIV_COLUMNS
        if _clean_str(entry.get(col)) in normalized_results["div"]
    )
    conf_pts = sum(
        mult["conf"]
        for col in CONF_COLUMNS
        if _clean_str(entry.get(col)) in normalized_results["conf"]
    )
    pro_pts = (
        mult["pro"]
        if _clean_str(entry.get(PRO_BOWL_COLUMN)).upper() in normalized_results["pro"]
        else 0
    )
    sb_pts = (
        mult["sb"]
        if _clean_str(entry.get(SUPER_BOWL_COLUMN)) in normalized_results["sb"]
        else 0
    )
    total = wc_pts + div_pts + conf_pts + pro_pts + sb_pts

    return {
        "Name": _clean_str(entry.get("Name")),
        "WC": wc_pts,
        "Div": div_pts,
        "Conf": conf_pts,
        "PB": pro_pts,
        "SB": sb_pts,
        "Total": total,
    }


def score_entries(
    entries: list[dict[str, Any]],
    results: dict[str, Any],
    scoring: dict[str, int] | None = None,
    seeds: dict[str, dict[int, str]] | None = None,
) -> list[dict[str, Any]]:
    """Score all entries and return them sorted by Total descending, Name ascending."""
    norm = normalize_results(results, seeds)
    scored = [score_entry(entry, norm, scoring) for entry in entries]
    scored.sort(key=lambda row: (-row["Total"], row["Name"].lower()))
    return scored


def score_simulated_entries(
    entries: list[dict[str, Any]],
    actual_results: dict[str, Any],
    simulated_results: dict[str, Any],
    scoring: dict[str, int] | None = None,
    seeds: dict[str, dict[int, str]] | None = None,
) -> list[dict[str, Any]]:
    """Score entries under both actual and simulated results, sorted by Simulated Total."""
    actual_norm = normalize_results(actual_results, seeds)
    sim_norm = normalize_results(simulated_results, seeds)

    rows: list[dict[str, Any]] = []
    for entry in entries:
        actual_row = score_entry(entry, actual_norm, scoring)
        sim_row = score_entry(entry, sim_norm, scoring)
        rows.append(
            {
                "Name": actual_row["Name"],
                "Current Total": actual_row["Total"],
                "Simulated Total": sim_row["Total"],
                "Gain": sim_row["Total"] - actual_row["Total"],
            }
        )

    rows.sort(
        key=lambda row: (-row["Simulated Total"], -row["Current Total"], row["Name"].lower())
    )
    return rows


def validate_submission(
    name: str | None,
    picks: dict[str, str | None],
) -> list[str]:
    """Return a list of missing-field errors for a bracket submission (empty = valid)."""
    errors: list[str] = []
    if not _clean_str(name):
        errors.append("Please enter your name.")

    for key, label in REQUIRED_PICK_FIELDS:
        if not _clean_str(picks.get(key)):
            errors.append(f"Missing pick: {label}")

    return errors


def build_submission_row(
    name: str,
    picks: dict[str, str],
    headers: list[str] | None = None,
) -> list[str]:
    """Build an ordered row matching the Google Sheet's header columns."""
    values = {"Name": _clean_str(name)}
    for key, _ in REQUIRED_PICK_FIELDS:
        values[key] = _clean_str(picks.get(key))

    cleaned_headers = [_clean_str(h) for h in (headers or []) if _clean_str(h)]
    target_headers = cleaned_headers if cleaned_headers else list(DEFAULT_SUBMISSION_HEADERS)
    return [values.get(col, "") for col in target_headers]

"""Pure NFL playoff bracket, reseeding, scoring, analysis, and submission logic.

This module intentionally avoids Streamlit and Google Sheets dependencies so
all business rules can be tested directly with Python's standard unittest suite.
"""

from __future__ import annotations

from collections import Counter
from typing import Any

import lookups
import season

WC_COLUMNS = ("WC1", "WC2", "WC3", "WC4", "WC5", "WC6")
DIV_COLUMNS = ("D1", "D2", "D3", "D4")
CONF_COLUMNS = ("AFC", "NFC")
PRO_BOWL_COLUMN = "PB"
SUPER_BOWL_COLUMN = "SB"
ALL_PICK_COLUMNS = (
    *WC_COLUMNS,
    *DIV_COLUMNS,
    *CONF_COLUMNS,
    PRO_BOWL_COLUMN,
    SUPER_BOWL_COLUMN,
)
TOTAL_GAMES = 14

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


def count_completed_games(
    results: dict[str, Any],
    seeds: dict[str, dict[int, str]] | None = None,
) -> int:
    """Return how many of the 14 playoff/Pro Bowl games have been decided."""
    norm = normalize_results(results, seeds)
    return (
        len(norm["wc"])
        + len(norm["div"])
        + len(norm["conf"])
        + len(norm["pro"])
        + len(norm["sb"])
    )


def has_pro_bowl(scoring: dict[str, int] | None = None) -> bool:
    """Return True if the Pro Bowl is included/scored for this season."""
    mult = scoring if scoring is not None else season.SCORING
    return mult.get("pro", 1) > 0


def pick_columns_for_season(scoring: dict[str, int] | None = None) -> tuple[str, ...]:
    """Return all active pick column keys for a season (omitting PB when Pro Bowl is disabled)."""
    if has_pro_bowl(scoring):
        return ALL_PICK_COLUMNS
    return (*WC_COLUMNS, *DIV_COLUMNS, *CONF_COLUMNS, SUPER_BOWL_COLUMN)


def total_games(scoring: dict[str, int] | None = None) -> int:
    """Return the total number of scored games in a season (14 with Pro Bowl, 13 without)."""
    return 14 if has_pro_bowl(scoring) else 13


def is_season_complete(
    results: dict[str, Any],
    seeds: dict[str, dict[int, str]] | None = None,
    scoring: dict[str, int] | None = None,
) -> bool:
    """Return True when every scored playoff game has a winner."""
    norm = normalize_results(results, seeds)
    mult = scoring if scoring is not None else season.SCORING
    pro_complete = True if mult.get("pro", 1) == 0 else len(norm["pro"]) == 1
    return (
        len(norm["wc"]) == 6
        and len(norm["div"]) == 4
        and len(norm["conf"]) == 2
        and pro_complete
        and len(norm["sb"]) == 1
    )


def get_eliminated_teams(
    results: dict[str, Any],
    seeds: dict[str, dict[int, str]] | None = None,
) -> set[str]:
    """Return the set of seeded team labels that have already been eliminated."""
    eliminated: set[str] = set()
    conf_champs: dict[str, str | None] = {"AFC": None, "NFC": None}

    for conf in ("AFC", "NFC"):
        decided_wc = get_decided_conference_winners(results, conf, "wc", seeds)
        wc_winners: list[str | None] = []
        for away, home in get_wild_card_matchups(conf, seeds):
            winner = find_decided_winner((away, home), decided_wc)
            wc_winners.append(winner)
            if winner is not None:
                eliminated.add(home if winner == away else away)

        div_matchups = get_divisional_matchups(conf, wc_winners, seeds)
        if div_matchups is None:
            continue

        decided_div = get_decided_conference_winners(results, conf, "div", seeds)
        div_winners: list[str | None] = []
        for away, home in div_matchups:
            winner = find_decided_winner((away, home), decided_div)
            div_winners.append(winner)
            if winner is not None:
                eliminated.add(home if winner == away else away)

        conf_matchup = get_conference_matchup(div_winners)
        if conf_matchup is None:
            continue

        decided_conf = get_decided_conference_winners(results, conf, "conf", seeds)
        champ = find_decided_winner(conf_matchup, decided_conf)
        conf_champs[conf] = champ
        if champ is not None:
            away, home = conf_matchup
            eliminated.add(home if champ == away else away)

    sb_matchup = get_super_bowl_matchup(conf_champs["AFC"], conf_champs["NFC"])
    sb_winner = slug_to_seed_label(results.get("super_bowl"), seeds)
    if sb_matchup is not None and sb_winner is not None:
        afc_champ, nfc_champ = sb_matchup
        if sb_winner == afc_champ:
            eliminated.add(nfc_champ)
        elif sb_winner == nfc_champ:
            eliminated.add(afc_champ)

    return eliminated


def _get_undecided_divisional_matchups(
    results: dict[str, Any],
    seeds: dict[str, dict[int, str]] | None = None,
) -> list[tuple[str, str]]:
    """Return known Divisional matchups that do not yet have a decided winner."""
    undecided: list[tuple[str, str]] = []
    for conf in ("AFC", "NFC"):
        decided_wc = get_decided_conference_winners(results, conf, "wc", seeds)
        wc_winners = [
            find_decided_winner(m, decided_wc)
            for m in get_wild_card_matchups(conf, seeds)
        ]
        div_matchups = get_divisional_matchups(conf, wc_winners, seeds)
        if div_matchups is None:
            continue
        decided_div = get_decided_conference_winners(results, conf, "div", seeds)
        for matchup in div_matchups:
            if find_decided_winner(matchup, decided_div) is None:
                undecided.append(matchup)
    return undecided


def evaluate_pick_status(
    column: str,
    pick: str | None,
    results: dict[str, Any],
    seeds: dict[str, dict[int, str]] | None = None,
    *,
    normalized_results: dict[str, set[str]] | None = None,
    eliminated_teams: set[str] | None = None,
) -> str:
    """Evaluate a single bracket pick as 'correct', 'wrong', 'pending', or 'empty'."""
    cleaned = _clean_str(pick)
    if not cleaned:
        return "empty"

    norm = (
        normalized_results
        if normalized_results is not None
        else normalize_results(results, seeds)
    )
    eliminated = (
        eliminated_teams
        if eliminated_teams is not None
        else get_eliminated_teams(results, seeds)
    )

    if column in WC_COLUMNS:
        if cleaned in norm["wc"]:
            return "correct"
        if cleaned in eliminated or len(norm["wc"]) == 6:
            return "wrong"
        return "pending"

    if column in DIV_COLUMNS:
        if cleaned in norm["div"]:
            return "correct"
        if cleaned in eliminated or len(norm["div"]) == 4:
            return "wrong"
        return "pending"

    if column in CONF_COLUMNS:
        if cleaned in norm["conf"]:
            return "correct"
        if cleaned in eliminated or len(norm["conf"]) == 2:
            return "wrong"
        return "pending"

    if column == PRO_BOWL_COLUMN:
        if not norm["pro"]:
            return "pending"
        return "correct" if cleaned.upper() in norm["pro"] else "wrong"

    if column == SUPER_BOWL_COLUMN:
        if cleaned in norm["sb"]:
            return "correct"
        if norm["sb"] or cleaned in eliminated:
            return "wrong"
        return "pending"

    return "pending"


def compute_max_possible(
    entry: dict[str, Any],
    results: dict[str, Any],
    scoring: dict[str, int] | None = None,
    seeds: dict[str, dict[int, str]] | None = None,
    *,
    normalized_results: dict[str, set[str]] | None = None,
    eliminated_teams: set[str] | None = None,
    undecided_div_matchups: list[tuple[str, str]] | None = None,
) -> int:
    """Calculate the maximum total points an entry can still achieve."""
    mult = scoring if scoring is not None else season.SCORING
    norm = (
        normalized_results
        if normalized_results is not None
        else normalize_results(results, seeds)
    )
    eliminated = (
        eliminated_teams
        if eliminated_teams is not None
        else get_eliminated_teams(results, seeds)
    )
    div_open = (
        undecided_div_matchups
        if undecided_div_matchups is not None
        else _get_undecided_divisional_matchups(results, seeds)
    )

    base = score_entry(entry, norm, mult)["Total"]
    remaining = 0

    # Wild Card pending picks (deduplicated)
    pending_wc = {
        _clean_str(entry.get(col))
        for col in WC_COLUMNS
        if evaluate_pick_status(
            col, entry.get(col), results, seeds,
            normalized_results=norm, eliminated_teams=eliminated,
        )
        == "pending"
    }
    remaining += len(pending_wc) * mult["wc"]

    # Divisional pending picks (cap to 1 winner per known undecided head-to-head matchup)
    pending_div = {
        _clean_str(entry.get(col))
        for col in DIV_COLUMNS
        if evaluate_pick_status(
            col, entry.get(col), results, seeds,
            normalized_results=norm, eliminated_teams=eliminated,
        )
        == "pending"
    }
    div_conflicts = sum(
        1 for away, home in div_open if away in pending_div and home in pending_div
    )
    remaining += max(0, len(pending_div) - div_conflicts) * mult["div"]

    # Conference Championship pending picks (at most 1 per conference)
    pending_conf_by_confs: set[str] = set()
    for col in CONF_COLUMNS:
        pick = _clean_str(entry.get(col))
        if (
            evaluate_pick_status(
                col, pick, results, seeds,
                normalized_results=norm, eliminated_teams=eliminated,
            )
            == "pending"
        ):
            slug = lookups.get_slug_from_label(pick)
            conf_key = lookups.get_team(slug)["conf"] if slug else col
            pending_conf_by_confs.add(conf_key)
    remaining += len(pending_conf_by_confs) * mult["conf"]

    # Pro Bowl pending pick
    if (
        evaluate_pick_status(
            PRO_BOWL_COLUMN, entry.get(PRO_BOWL_COLUMN), results, seeds,
            normalized_results=norm, eliminated_teams=eliminated,
        )
        == "pending"
    ):
        remaining += mult["pro"]

    # Super Bowl pending pick
    if (
        evaluate_pick_status(
            SUPER_BOWL_COLUMN, entry.get(SUPER_BOWL_COLUMN), results, seeds,
            normalized_results=norm, eliminated_teams=eliminated,
        )
        == "pending"
    ):
        remaining += mult["sb"]

    return base + remaining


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
    """Score all entries with Max Possible and Status, sorted by Total desc, Max Possible desc."""
    if not entries:
        return []

    norm = normalize_results(results, seeds)
    eliminated = get_eliminated_teams(results, seeds)
    div_open = _get_undecided_divisional_matchups(results, seeds)
    complete = is_season_complete(results, seeds, scoring)

    scored: list[dict[str, Any]] = []
    for entry in entries:
        row = score_entry(entry, norm, scoring)
        row["Max Possible"] = compute_max_possible(
            entry,
            results,
            scoring,
            seeds,
            normalized_results=norm,
            eliminated_teams=eliminated,
            undecided_div_matchups=div_open,
        )
        scored.append(row)

    leader_score = max(row["Total"] for row in scored)
    leader_count = sum(1 for row in scored if row["Total"] == leader_score)

    for row in scored:
        if complete:
            if row["Total"] == leader_score:
                row["Status"] = "🏆 Champion" if leader_count == 1 else "🏆 Co-Champion"
            else:
                row["Status"] = "Finished"
        else:
            if row["Max Possible"] < leader_score:
                row["Status"] = "Eliminated"
            elif row["Total"] == leader_score and leader_score > 0:
                row["Status"] = "Leader" if leader_count == 1 else "Tied 1st"
            elif row["Max Possible"] == leader_score and row["Total"] < leader_score:
                row["Status"] = "Can Tie"
            else:
                row["Status"] = "Alive"

    scored.sort(key=lambda row: (-row["Total"], -row["Max Possible"], row["Name"].lower()))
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


def compute_pick_popularity(
    entries: list[dict[str, Any]],
    columns: tuple[str, ...] | list[str],
) -> list[dict[str, Any]]:
    """Compute pick counts and percentages across `entries` for the specified columns."""
    total_entries = len(entries)
    if total_entries == 0:
        return []

    counts: Counter[str] = Counter()
    for entry in entries:
        seen_in_entry: set[str] = set()
        for col in columns:
            val = _clean_str(entry.get(col))
            if val and val not in seen_in_entry:
                counts[val] += 1
                seen_in_entry.add(val)

    rows = [
        {
            "Pick": pick,
            "Count": count,
            "Pct": round((count / total_entries) * 100, 1),
        }
        for pick, count in counts.items()
    ]
    rows.sort(key=lambda row: (-row["Count"], row["Pick"]))
    return rows


def find_duplicate_name(
    name: str | None,
    existing_entries: list[dict[str, Any]],
) -> str | None:
    """Return the matching existing Name if `name` already exists (case-insensitive)."""
    cleaned = _clean_str(name).lower()
    if not cleaned:
        return None
    for entry in existing_entries:
        existing = _clean_str(entry.get("Name"))
        if existing.lower() == cleaned:
            return existing
    return None


def validate_submission(
    name: str | None,
    picks: dict[str, str | None],
    scoring: dict[str, int] | None = None,
) -> list[str]:
    """Return a list of missing-field errors for a bracket submission (empty = valid)."""
    errors: list[str] = []
    if not _clean_str(name):
        errors.append("Please enter your name.")

    include_pb = has_pro_bowl(scoring)
    for key, label in REQUIRED_PICK_FIELDS:
        if key == PRO_BOWL_COLUMN and not include_pb:
            continue
        if not _clean_str(picks.get(key)):
            errors.append(f"Missing pick: {label}")

    return errors


def build_submission_row(
    name: str,
    picks: dict[str, str],
    headers: list[str] | None = None,
    scoring: dict[str, int] | None = None,
) -> list[str]:
    """Build an ordered row matching the Google Sheet's header columns."""
    values = {"Name": _clean_str(name)}
    for key, _ in REQUIRED_PICK_FIELDS:
        values[key] = _clean_str(picks.get(key))

    cleaned_headers = [_clean_str(h) for h in (headers or []) if _clean_str(h)]
    if cleaned_headers:
        target_headers = cleaned_headers
    elif has_pro_bowl(scoring):
        target_headers = list(DEFAULT_SUBMISSION_HEADERS)
    else:
        target_headers = [h for h in DEFAULT_SUBMISSION_HEADERS if h != PRO_BOWL_COLUMN]
    return [values.get(col, "") for col in target_headers]

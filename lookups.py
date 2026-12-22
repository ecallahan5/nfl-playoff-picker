"""Static NFL team metadata, logos, and team-label helpers."""

from __future__ import annotations

_ESPN_LOGO_BASE = "https://a.espncdn.com/i/teamlogos/nfl/500"

AFC_LOGO = f"{_ESPN_LOGO_BASE}/afc.png"
NFC_LOGO = f"{_ESPN_LOGO_BASE}/nfc.png"
PRO_BOWL_LOGO = "https://static.www.nfl.com/image/private/t_q-best/league/rxd0qrygbde1lyvyg4hs"
SUPER_BOWL_LOGO = "https://upload.wikimedia.org/wikipedia/en/e/ed/Super_Bowl_LXI_Logo.svg"

# Lowercase aliases kept for backwards compatibility
afc_logo = AFC_LOGO
nfc_logo = NFC_LOGO
pro_bowl_logo = PRO_BOWL_LOGO
super_bowl_logo = SUPER_BOWL_LOGO

TEAMS: list[dict[str, str]] = [
    # AFC East
    {"slug": "BUF", "name": "Buffalo Bills", "conf": "AFC", "helmet": f"{_ESPN_LOGO_BASE}/buf.png"},
    {"slug": "NE", "name": "New England Patriots", "conf": "AFC", "helmet": f"{_ESPN_LOGO_BASE}/ne.png"},
    {"slug": "NYJ", "name": "New York Jets", "conf": "AFC", "helmet": f"{_ESPN_LOGO_BASE}/nyj.png"},
    {"slug": "MIA", "name": "Miami Dolphins", "conf": "AFC", "helmet": f"{_ESPN_LOGO_BASE}/mia.png"},
    # AFC North
    {"slug": "CIN", "name": "Cincinnati Bengals", "conf": "AFC", "helmet": f"{_ESPN_LOGO_BASE}/cin.png"},
    {"slug": "BAL", "name": "Baltimore Ravens", "conf": "AFC", "helmet": f"{_ESPN_LOGO_BASE}/bal.png"},
    {"slug": "PIT", "name": "Pittsburgh Steelers", "conf": "AFC", "helmet": f"{_ESPN_LOGO_BASE}/pit.png"},
    {"slug": "CLE", "name": "Cleveland Browns", "conf": "AFC", "helmet": f"{_ESPN_LOGO_BASE}/cle.png"},
    # AFC South
    {"slug": "JAX", "name": "Jacksonville Jaguars", "conf": "AFC", "helmet": f"{_ESPN_LOGO_BASE}/jax.png"},
    {"slug": "HOU", "name": "Houston Texans", "conf": "AFC", "helmet": f"{_ESPN_LOGO_BASE}/hou.png"},
    {"slug": "IND", "name": "Indianapolis Colts", "conf": "AFC", "helmet": f"{_ESPN_LOGO_BASE}/ind.png"},
    {"slug": "TEN", "name": "Tennessee Titans", "conf": "AFC", "helmet": f"{_ESPN_LOGO_BASE}/ten.png"},
    # AFC West
    {"slug": "KC", "name": "Kansas City Chiefs", "conf": "AFC", "helmet": f"{_ESPN_LOGO_BASE}/kc.png"},
    {"slug": "LV", "name": "Las Vegas Raiders", "conf": "AFC", "helmet": f"{_ESPN_LOGO_BASE}/lv.png"},
    {"slug": "LAC", "name": "Los Angeles Chargers", "conf": "AFC", "helmet": f"{_ESPN_LOGO_BASE}/lac.png"},
    {"slug": "DEN", "name": "Denver Broncos", "conf": "AFC", "helmet": f"{_ESPN_LOGO_BASE}/den.png"},
    # NFC East
    {"slug": "PHI", "name": "Philadelphia Eagles", "conf": "NFC", "helmet": f"{_ESPN_LOGO_BASE}/phi.png"},
    {"slug": "DAL", "name": "Dallas Cowboys", "conf": "NFC", "helmet": f"{_ESPN_LOGO_BASE}/dal.png"},
    {"slug": "NYG", "name": "New York Giants", "conf": "NFC", "helmet": f"{_ESPN_LOGO_BASE}/nyg.png"},
    {"slug": "WAS", "name": "Washington Commanders", "conf": "NFC", "helmet": f"{_ESPN_LOGO_BASE}/wsh.png"},
    # NFC North
    {"slug": "MIN", "name": "Minnesota Vikings", "conf": "NFC", "helmet": f"{_ESPN_LOGO_BASE}/min.png"},
    {"slug": "GB", "name": "Green Bay Packers", "conf": "NFC", "helmet": f"{_ESPN_LOGO_BASE}/gb.png"},
    {"slug": "CHI", "name": "Chicago Bears", "conf": "NFC", "helmet": f"{_ESPN_LOGO_BASE}/chi.png"},
    {"slug": "DET", "name": "Detroit Lions", "conf": "NFC", "helmet": f"{_ESPN_LOGO_BASE}/det.png"},
    # NFC South
    {"slug": "TB", "name": "Tampa Bay Buccaneers", "conf": "NFC", "helmet": f"{_ESPN_LOGO_BASE}/tb.png"},
    {"slug": "NO", "name": "New Orleans Saints", "conf": "NFC", "helmet": f"{_ESPN_LOGO_BASE}/no.png"},
    {"slug": "CAR", "name": "Carolina Panthers", "conf": "NFC", "helmet": f"{_ESPN_LOGO_BASE}/car.png"},
    {"slug": "ATL", "name": "Atlanta Falcons", "conf": "NFC", "helmet": f"{_ESPN_LOGO_BASE}/atl.png"},
    # NFC West
    {"slug": "SF", "name": "San Francisco 49ers", "conf": "NFC", "helmet": f"{_ESPN_LOGO_BASE}/sf.png"},
    {"slug": "SEA", "name": "Seattle Seahawks", "conf": "NFC", "helmet": f"{_ESPN_LOGO_BASE}/sea.png"},
    {"slug": "ARI", "name": "Arizona Cardinals", "conf": "NFC", "helmet": f"{_ESPN_LOGO_BASE}/ari.png"},
    {"slug": "LAR", "name": "Los Angeles Rams", "conf": "NFC", "helmet": f"{_ESPN_LOGO_BASE}/lar.png"},
]

TEAMS_BY_SLUG: dict[str, dict[str, str]] = {team["slug"]: team for team in TEAMS}
TEAMS_BY_NAME: dict[str, dict[str, str]] = {team["name"]: team for team in TEAMS}

CONF_LOGOS: dict[str, str] = {
    "AFC": AFC_LOGO,
    "NFC": NFC_LOGO,
}


def get_team(slug: str) -> dict[str, str]:
    """Return team metadata by 2-3 letter slug (e.g., 'SEA')."""
    key = slug.strip().upper()
    if key not in TEAMS_BY_SLUG:
        raise KeyError(f"Unknown team slug: {slug!r}")
    return TEAMS_BY_SLUG[key]


def format_seed_label(seed: int | str, slug: str) -> str:
    """Format a seeded team label matching the Google Sheet schema (e.g., '1. Seattle Seahawks')."""
    team = get_team(slug)
    return f"{int(seed)}. {team['name']}"


def parse_seed_label(label: str) -> tuple[int | None, str]:
    """Parse a seeded team label like '1. Seattle Seahawks' into (seed, team_name)."""
    cleaned = label.strip()
    if ". " in cleaned:
        prefix, name = cleaned.split(". ", 1)
        if prefix.isdigit():
            return int(prefix), name.strip()
    return None, cleaned


def get_slug_from_label(label_or_slug: str | None) -> str | None:
    """Resolve a team slug from a slug ('SEA'), team name, or seeded label ('1. Seattle Seahawks')."""
    if not label_or_slug:
        return None
    cleaned = label_or_slug.strip()
    upper = cleaned.upper()
    if upper in TEAMS_BY_SLUG:
        return upper
    _, name = parse_seed_label(cleaned)
    team = TEAMS_BY_NAME.get(name)
    return team["slug"] if team else None


def get_helmet_url(label_or_slug: str | None) -> str | None:
    """Return the logo image URL for a team slug, team name, or seeded label."""
    slug = get_slug_from_label(label_or_slug)
    return TEAMS_BY_SLUG[slug]["helmet"] if slug else None

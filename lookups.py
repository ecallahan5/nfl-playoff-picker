"""Static NFL team metadata, logos, and team-label helpers."""

from __future__ import annotations

AFC_LOGO = "https://content.sportslogos.net/logos/7/1010/full/4cgcwgzbffxlpcbuj94601x5c.gif"
NFC_LOGO = "https://content.sportslogos.net/logos/7/1012/full/rkqnfgtgwky3sf8viwrmze8me.gif"
PRO_BOWL_LOGO = "https://static.www.nfl.com/image/private/t_q-best/league/rxd0qrygbde1lyvyg4hs"
SUPER_BOWL_LOGO = "https://upload.wikimedia.org/wikipedia/en/e/ed/Super_Bowl_LXI_Logo.svg"

# Lowercase aliases kept for backwards compatibility
afc_logo = AFC_LOGO
nfc_logo = NFC_LOGO
pro_bowl_logo = PRO_BOWL_LOGO
super_bowl_logo = SUPER_BOWL_LOGO

TEAMS: list[dict[str, str]] = [
    # AFC East
    {"slug": "BUF", "name": "Buffalo Bills", "conf": "AFC", "helmet": "https://content.sportslogos.net/logos/7/149/full/buffalo_bills_logo_helmet_2021_sportslogosnet-4815.png"},
    {"slug": "NE", "name": "New England Patriots", "conf": "AFC", "helmet": "https://content.sportslogos.net/logos/7/151/full/ki7ghgfrfy7ufmkza3fetxz64.png"},
    {"slug": "NYJ", "name": "New York Jets", "conf": "AFC", "helmet": "https://content.sportslogos.net/logos/7/152/full/8989_new_york_jets-helmet-2019.png"},
    {"slug": "MIA", "name": "Miami Dolphins", "conf": "AFC", "helmet": "https://content.sportslogos.net/logos/7/150/full/5586_miami_dolphins-helmet-2018.png"},
    # AFC North
    {"slug": "CIN", "name": "Cincinnati Bengals", "conf": "AFC", "helmet": "https://content.sportslogos.net/logos/7/154/full/ftn3942al0p6xnzh9lv9v11hl.png"},
    {"slug": "BAL", "name": "Baltimore Ravens", "conf": "AFC", "helmet": "https://content.sportslogos.net/logos/7/153/full/317.png"},
    {"slug": "PIT", "name": "Pittsburgh Steelers", "conf": "AFC", "helmet": "https://content.sportslogos.net/logos/7/156/full/972.png"},
    {"slug": "CLE", "name": "Cleveland Browns", "conf": "AFC", "helmet": "https://content.sportslogos.net/logos/7/155/full/8711_cleveland_browns-helmet-2015.png"},
    # AFC South
    {"slug": "JAX", "name": "Jacksonville Jaguars", "conf": "AFC", "helmet": "https://content.sportslogos.net/logos/7/159/full/3944_jacksonville_jaguars-helmet-2018.png"},
    {"slug": "HOU", "name": "Houston Texans", "conf": "AFC", "helmet": "https://content.sportslogos.net/logos/7/157/full/569.png"},
    {"slug": "IND", "name": "Indianapolis Colts", "conf": "AFC", "helmet": "https://content.sportslogos.net/logos/7/158/full/2ufhm4emsi0ga30iwqjru46mm.png"},
    {"slug": "TEN", "name": "Tennessee Titans", "conf": "AFC", "helmet": "https://content.sportslogos.net/logos/7/160/full/6034_tennessee_titans-helmet-2018.png"},
    # AFC West
    {"slug": "KC", "name": "Kansas City Chiefs", "conf": "AFC", "helmet": "https://content.sportslogos.net/logos/7/162/full/mbtef36mxmdxosrpvl4hf3e8i.png"},
    {"slug": "LV", "name": "Las Vegas Raiders", "conf": "AFC", "helmet": "https://content.sportslogos.net/logos/7/6708/full/4168_las_vegas_raiders-helmet-2020.png"},
    {"slug": "LAC", "name": "Los Angeles Chargers", "conf": "AFC", "helmet": "https://content.sportslogos.net/logos/7/6446/full/4290_los_angeles__chargers-helmet-2020.png"},
    {"slug": "DEN", "name": "Denver Broncos", "conf": "AFC", "helmet": "https://content.sportslogos.net/logos/7/161/full/gvbg3heqpbbmfh36ece0v7b67.png"},
    # NFC East
    {"slug": "PHI", "name": "Philadelphia Eagles", "conf": "NFC", "helmet": "https://content.sportslogos.net/logos/7/167/full/58p6tm0b3zr4dsrhevp12uva4.png"},
    {"slug": "DAL", "name": "Dallas Cowboys", "conf": "NFC", "helmet": "https://content.sportslogos.net/logos/7/165/full/o1wgfvp4km9109vj1p4fkq212.png"},
    {"slug": "NYG", "name": "New York Giants", "conf": "NFC", "helmet": "https://content.sportslogos.net/logos/7/166/full/80fw425vg3404shgkeonlmsgf.png"},
    {"slug": "WAS", "name": "Washington Commanders", "conf": "NFC", "helmet": "https://content.sportslogos.net/logos/7/6832/full/washington_commanders_logo_helmet_2022_sportslogosnet-9702.png"},
    # NFC North
    {"slug": "MIN", "name": "Minnesota Vikings", "conf": "NFC", "helmet": "https://content.sportslogos.net/logos/7/172/full/4790_minnesota_vikings-helmet-2013.png"},
    {"slug": "GB", "name": "Green Bay Packers", "conf": "NFC", "helmet": "https://content.sportslogos.net/logos/7/171/full/559.png"},
    {"slug": "CHI", "name": "Chicago Bears", "conf": "NFC", "helmet": "https://content.sportslogos.net/logos/7/169/full/a8zlwo4e91wi3srhc2f18l5w6.png"},
    {"slug": "DET", "name": "Detroit Lions", "conf": "NFC", "helmet": "https://content.sportslogos.net/logos/7/170/full/5885_detroit_lions-helmet-2017.png"},
    # NFC South
    {"slug": "TB", "name": "Tampa Bay Buccaneers", "conf": "NFC", "helmet": "https://content.sportslogos.net/logos/7/176/full/5717_tampa_bay_buccaneers-helmet-2020.png"},
    {"slug": "NO", "name": "New Orleans Saints", "conf": "NFC", "helmet": "https://content.sportslogos.net/logos/7/175/full/910.png"},
    {"slug": "CAR", "name": "Carolina Panthers", "conf": "NFC", "helmet": "https://content.sportslogos.net/logos/7/174/full/8708_carolina_panthers-helmet-2012.png"},
    {"slug": "ATL", "name": "Atlanta Falcons", "conf": "NFC", "helmet": "https://content.sportslogos.net/logos/7/173/full/3438_atlanta_falcons-helmet-2020.png"},
    # NFC West
    {"slug": "SF", "name": "San Francisco 49ers", "conf": "NFC", "helmet": "https://content.sportslogos.net/logos/7/179/full/vj3mzax8z0hvgafjtsccwcqde.png"},
    {"slug": "SEA", "name": "Seattle Seahawks", "conf": "NFC", "helmet": "https://content.sportslogos.net/logos/7/180/full/3736_seattle_seahawks-helmet-2012.png"},
    {"slug": "ARI", "name": "Arizona Cardinals", "conf": "NFC", "helmet": "https://content.sportslogos.net/logos/7/177/full/arizona_cardinals_logo_helmet_20059980.png"},
    {"slug": "LAR", "name": "Los Angeles Rams", "conf": "NFC", "helmet": "https://content.sportslogos.net/logos/7/5941/full/3521_los_angeles_rams-helmet-2020.png"},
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
    """Return the helmet image URL for a team slug, team name, or seeded label."""
    slug = get_slug_from_label(label_or_slug)
    return TEAMS_BY_SLUG[slug]["helmet"] if slug else None

"""Data layer for Google Sheets (live seasons) and local CSVs (archived seasons)."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

import gspread
import streamlit as st
from google.oauth2 import service_account

import bracket
import config
import season

SCOPES = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/drive",
]

NEW_SHEET_HEADERS = [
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
    "AFC",
    "NFC",
    "PB",
    "SB",
]

_USE_CURRENT_SEASON: Any = object()
_REPO_ROOT = Path(__file__).resolve().parent


@st.cache_resource
def _get_client() -> gspread.Client:
    """Create and cache an authorized gspread client using google-auth."""
    creds_info = json.loads(config.google_credentials, strict=False)
    creds = service_account.Credentials.from_service_account_info(
        creds_info,
        scopes=SCOPES,
    )
    return gspread.authorize(creds)


def _resolve_worksheet_name(worksheet_name: Any) -> str | None:
    if worksheet_name is _USE_CURRENT_SEASON:
        return season.WORKSHEET_NAME
    return worksheet_name


def _default_sheet_headers() -> list[str]:
    """Return header columns for newly created season tabs (omitting PB when disabled)."""
    if bracket.has_pro_bowl(season.SCORING):
        return list(NEW_SHEET_HEADERS)
    return [h for h in NEW_SHEET_HEADERS if h != bracket.PRO_BOWL_COLUMN]


def _get_worksheet(
    worksheet_name: Any = _USE_CURRENT_SEASON,
    *,
    create_if_missing: bool = True,
) -> gspread.Worksheet:
    """Open the requested worksheet tab (or index 0 when None), creating it if missing."""
    client = _get_client()
    spreadsheet = client.open_by_url(config.google_sheet_url)

    target_name = _resolve_worksheet_name(worksheet_name)
    if not target_name:
        return spreadsheet.get_worksheet(0)

    try:
        return spreadsheet.worksheet(target_name)
    except gspread.WorksheetNotFound:
        if not create_if_missing:
            raise
        headers = _default_sheet_headers()
        worksheet = spreadsheet.add_worksheet(
            title=target_name,
            rows=200,
            cols=len(headers),
        )
        worksheet.append_row(headers)
        return worksheet


@st.cache_data(ttl=60, show_spinner="Loading entries from Google Sheets...")
def _load_entries_cached(worksheet_name: str | None) -> list[dict[str, Any]]:
    """Fetch all submitted bracket entries from the specified worksheet tab."""
    worksheet = _get_worksheet(worksheet_name)
    return worksheet.get_all_records()


@st.cache_data
def _load_csv_entries_cached(csv_rel_path: str) -> list[dict[str, Any]]:
    """Load archived bracket entries from a local CSV file in the repository."""
    path = Path(csv_rel_path)
    if not path.is_absolute():
        path = _REPO_ROOT / path
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_entries(worksheet_name: Any = _USE_CURRENT_SEASON) -> list[dict[str, Any]]:
    """Return all submitted entries for the current (or requested) Google Sheet tab."""
    target = _resolve_worksheet_name(worksheet_name)
    return _load_entries_cached(target)


def load_season_entries(season_cfg: dict[str, Any]) -> list[dict[str, Any]]:
    """Load entries for a season config dict (local CSV if archived, else Google Sheets)."""
    csv_path = season_cfg.get("csv_path")
    if csv_path:
        return _load_csv_entries_cached(csv_path)
    return load_entries(season_cfg.get("worksheet_name"))


def clear_entries_cache() -> None:
    """Clear the cached entries so the next read fetches fresh data."""
    _load_entries_cached.clear()
    _load_csv_entries_cached.clear()


def append_entry(
    name: str,
    picks: dict[str, str],
    worksheet_name: Any = _USE_CURRENT_SEASON,
) -> None:
    """Append a validated bracket submission to the season worksheet and invalidate cache."""
    worksheet = _get_worksheet(worksheet_name)
    headers = worksheet.row_values(1)
    if not headers:
        headers = _default_sheet_headers()
        worksheet.append_row(headers)

    row = bracket.build_submission_row(name, picks, headers=headers, scoring=season.SCORING)
    worksheet.append_row(row)
    clear_entries_cache()

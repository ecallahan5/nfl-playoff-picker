"""Google Sheets data layer with per-season worksheet tabs and Streamlit caching."""

from __future__ import annotations

import json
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
        worksheet = spreadsheet.add_worksheet(
            title=target_name,
            rows=200,
            cols=len(NEW_SHEET_HEADERS),
        )
        worksheet.append_row(NEW_SHEET_HEADERS)
        return worksheet


@st.cache_data(ttl=60, show_spinner="Loading entries from Google Sheets...")
def _load_entries_cached(worksheet_name: str | None) -> list[dict[str, Any]]:
    """Fetch all submitted bracket entries from the specified worksheet tab."""
    worksheet = _get_worksheet(worksheet_name)
    return worksheet.get_all_records()


def load_entries(worksheet_name: Any = _USE_CURRENT_SEASON) -> list[dict[str, Any]]:
    """Return all submitted entries for the current (or requested) season tab."""
    target = _resolve_worksheet_name(worksheet_name)
    return _load_entries_cached(target)


def clear_entries_cache() -> None:
    """Clear the cached entries so the next read fetches fresh data."""
    _load_entries_cached.clear()


def append_entry(
    name: str,
    picks: dict[str, str],
    worksheet_name: Any = _USE_CURRENT_SEASON,
) -> None:
    """Append a validated bracket submission to the season worksheet and invalidate cache."""
    worksheet = _get_worksheet(worksheet_name)
    headers = worksheet.row_values(1)
    if not headers:
        worksheet.append_row(NEW_SHEET_HEADERS)
        headers = NEW_SHEET_HEADERS

    row = bracket.build_submission_row(name, picks, headers=headers)
    worksheet.append_row(row)
    clear_entries_cache()

"""Google Sheets data layer with Streamlit caching."""

from __future__ import annotations

import json
from typing import Any

import gspread
import streamlit as st
from google.oauth2 import service_account

import bracket
import config

SCOPES = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/drive",
]


@st.cache_resource
def _get_client() -> gspread.Client:
    """Create and cache an authorized gspread client using google-auth."""
    creds_info = json.loads(config.google_credentials, strict=False)
    creds = service_account.Credentials.from_service_account_info(
        creds_info,
        scopes=SCOPES,
    )
    return gspread.authorize(creds)


def _get_worksheet() -> gspread.Worksheet:
    """Open the configured Google Sheet's primary worksheet."""
    client = _get_client()
    return client.open_by_url(config.google_sheet_url).get_worksheet(0)


@st.cache_data(ttl=60, show_spinner="Loading entries from Google Sheets...")
def load_entries() -> list[dict[str, Any]]:
    """Fetch all submitted bracket entries from the Google Sheet."""
    worksheet = _get_worksheet()
    return worksheet.get_all_records()


def clear_entries_cache() -> None:
    """Clear the cached entries so the next read fetches fresh data."""
    load_entries.clear()


def append_entry(name: str, picks: dict[str, str]) -> None:
    """Append a validated bracket submission to the Google Sheet and invalidate cache."""
    worksheet = _get_worksheet()
    headers = worksheet.row_values(1)
    row = bracket.build_submission_row(name, picks, headers=headers)
    worksheet.append_row(row)
    clear_entries_cache()

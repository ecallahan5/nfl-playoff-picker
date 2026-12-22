"""Shared Streamlit UI components."""

from __future__ import annotations

from typing import Any

import streamlit as st

import season


def select_season_sidebar() -> dict[str, Any]:
    """Render a persistent Season switcher in the sidebar and return the chosen season dict."""
    all_seasons = season.get_all_seasons()
    years = list(all_seasons.keys())

    selected_year = st.sidebar.selectbox(
        "Season",
        options=years,
        format_func=lambda y: (
            f"{y} (Current)" if y == season.SEASON_YEAR else f"{y} (Archive)"
        ),
        key="selected_season_year",
    )
    return all_seasons[selected_year]

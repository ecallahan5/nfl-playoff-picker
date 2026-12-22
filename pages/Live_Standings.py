"""Streamlit page displaying live playoff standings."""

from __future__ import annotations

import pandas as pd
import streamlit as st

import bracket
import season
import sheets

st.set_page_config(
    page_title=f"Live {season.SEASON_YEAR} Standings",
    layout="wide",
)

header_col, refresh_col = st.columns([5, 1])
with header_col:
    st.header(f"Live {season.SEASON_YEAR} Standings")
with refresh_col:
    if st.button("Refresh", use_container_width=True):
        sheets.clear_entries_cache()
        st.rerun()

entries = sheets.load_entries()
if not entries:
    st.info("No entries have been submitted yet.")
    st.stop()

scored_rows = bracket.score_entries(entries, season.RESULTS, season.SCORING)
standings_df = pd.DataFrame(scored_rows).set_index("Name")
display_cols = ["Total", "WC", "Div", "Conf", "PB", "SB"]

st.dataframe(standings_df[display_cols], use_container_width=True)

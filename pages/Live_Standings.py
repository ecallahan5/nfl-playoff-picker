"""Streamlit page displaying live playoff standings, max possible points, and status."""

from __future__ import annotations

import pandas as pd
import streamlit as st

import bracket
import season
import sheets
import ui

st.set_page_config(
    page_title="Live Standings",
    layout="wide",
)

active = ui.select_season_sidebar()
year = active["year"]
seeds = active["seeds"]
results = active["results"]
scoring = active["scoring"]

header_col, refresh_col = st.columns([5, 1])
with header_col:
    label_suffix = "" if year == season.SEASON_YEAR else " (Archive)"
    st.header(f"Live {year} Standings{label_suffix}")
with refresh_col:
    if st.button("Refresh", use_container_width=True):
        sheets.clear_entries_cache()
        st.rerun()

entries = sheets.load_season_entries(active)
if not entries:
    msg = f"No entries have been submitted yet for {year}."
    if year == season.SEASON_YEAR and season.ARCHIVED_SEASONS:
        latest_archive = max(season.ARCHIVED_SEASONS.keys())
        msg += f" Switch to **{latest_archive} (Archive)** in the sidebar to view past standings!"
    st.info(msg)
    st.stop()

scored_rows = bracket.score_entries(entries, results, scoring, seeds)
completed = bracket.count_completed_games(results, seeds)
total_games = bracket.total_games(scoring)
complete = bracket.is_season_complete(results, seeds, scoring)

top_score = scored_rows[0]["Total"]
leaders = [r["Name"] for r in scored_rows if r["Total"] == top_score]
leader_display = (
    leaders[0] if len(leaders) == 1 else f"{len(leaders)}-way tie ({top_score} pts)"
)
alive_count = sum(
    1 for r in scored_rows if r["Status"] not in ("Eliminated", "Finished")
)

m1, m2, m3, m4 = st.columns(4)
m1.metric("Entries", len(scored_rows))
m2.metric("Champion" if complete else "Current Leader", leader_display)
m3.metric("Games Completed", f"{completed} / {total_games}")
m4.metric("Winners" if complete else "Still Alive", alive_count)

st.divider()

standings_df = pd.DataFrame(scored_rows).set_index("Name")
display_cols = (
    ["Total", "Max Possible", "Status", "WC", "Div", "Conf", "PB", "SB"]
    if scoring.get("pro", 1) > 0
    else ["Total", "Max Possible", "Status", "WC", "Div", "Conf", "SB"]
)

st.dataframe(standings_df[display_cols], use_container_width=True)

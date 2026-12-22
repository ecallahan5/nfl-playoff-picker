"""All-Time Hall of Fame & 21-Season History (2006-2026)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

import history

st.set_page_config(
    page_title="All-Time Hall of Fame",
    layout="wide",
)

data = history.load_all_time_history()
years = data["years"]

st.title(f"All-Time Hall of Fame ({min(years)}–{max(years)})")
st.caption(
    f"Complete history across **{len(years)} annual NFL Playoff Bracket Competitions** "
    f"from Matt Sprague's archives and live sheets."
)

include_samples = st.sidebar.checkbox("Include Sample Brackets", value=False)
min_entries = st.sidebar.slider(
    "Minimum Entries (Career Leaderboard)",
    min_value=1,
    max_value=15,
    value=1,
    help="Filter career averages to regular participants (e.g., 5+ or 6+ seasons).",
)

full_leaderboard = history.build_career_leaderboard(
    data, min_entries=1, include_samples=include_samples
)
filtered_leaderboard = history.build_career_leaderboard(
    data, min_entries=min_entries, include_samples=include_samples
)
champions_by_year = history.build_champions_by_year(
    data, include_samples=include_samples
)

# ---------------------------------------------------------------------------
# Top KPI Cards
# ---------------------------------------------------------------------------
points_leader = full_leaderboard[0]
most_titles_val = max(r["Titles"] for r in full_leaderboard)
title_leaders = [r["Player"] for r in full_leaderboard if r["Titles"] == most_titles_val]
title_leader_label = (
    title_leaders[0]
    if len(title_leaders) == 1
    else f"{len(title_leaders)}-way tie"
)
single_season_best = max(full_leaderboard, key=lambda r: (r["Best Score"], r["Best Year"]))

m1, m2, m3, m4 = st.columns(4)
m1.metric("Seasons", len(years), f"{min(years)}–{max(years)}")
m2.metric(
    "All-Time Points Leader",
    points_leader["Player"],
    f"{points_leader['Total Points']} pts ({points_leader['Entries']} yrs)",
)
m3.metric(
    "Most Championships",
    title_leader_label,
    f"{most_titles_val} titles",
)
m4.metric(
    "Single-Season Record",
    f"{single_season_best['Best Score']} pts",
    f"{single_season_best['Player']} ({single_season_best['Best Year']})",
)

st.divider()

tab_career, tab_champions, tab_regions, tab_grid = st.tabs(
    [
        "🏆 Career Leaderboard",
        "📅 Champions by Year",
        "🗺️ Regional Battle",
        "📊 21-Year Grid & Trends",
    ]
)

# ---------------------------------------------------------------------------
# Tab 1: Career Leaderboard
# ---------------------------------------------------------------------------
with tab_career:
    if not filtered_leaderboard:
        st.info(f"No players have entered at least {min_entries} seasons.")
    else:
        lb_df = pd.DataFrame(filtered_leaderboard).set_index("Player")
        st.dataframe(
            lb_df,
            use_container_width=True,
            column_config={"Best Year": st.column_config.NumberColumn(format="%d")},
        )

        c1, c2 = st.columns(2)
        with c1:
            st.subheader("Top 15 — All-Time Total Points", divider=True)
            top_pts_df = lb_df.head(15)[["Total Points"]]
            st.bar_chart(top_pts_df)
        with c2:
            st.subheader(
                f"Top 15 — Points Per Entry ({min_entries}+ seasons)",
                divider=True,
            )
            top_avg_df = (
                lb_df.sort_values(by=["Pts / Entry", "Total Points"], ascending=False)
                .head(15)[["Pts / Entry"]]
            )
            st.bar_chart(top_avg_df)

# ---------------------------------------------------------------------------
# Tab 2: Champions by Year
# ---------------------------------------------------------------------------
with tab_champions:
    champs_df = pd.DataFrame(champions_by_year)
    champs_df["Year"] = champs_df["Year"].astype(str)
    champs_df = champs_df.set_index("Year")
    st.dataframe(champs_df, use_container_width=True)

    st.subheader("Winning Score vs. Pool Average Over Time", divider=True)
    trend_df = champs_df[["Winning Score", "Pool Avg"]].sort_index()
    st.line_chart(trend_df)

# ---------------------------------------------------------------------------
# Tab 3: Regional Battle
# ---------------------------------------------------------------------------
with tab_regions:
    regional_rows = history.build_regional_summary(
        data, include_samples=include_samples
    )
    reg_df = pd.DataFrame(regional_rows).set_index("Region")
    st.dataframe(
        reg_df[["Players", "Entries", "Total Points", "Pts / Entry", "Titles"]],
        use_container_width=True,
    )

    c_r1, c_r2 = st.columns(2)
    with c_r1:
        st.subheader("Total Points by Region", divider=True)
        st.bar_chart(reg_df[["Total Points"]])
    with c_r2:
        st.subheader("Points Per Entry by Region", divider=True)
        st.bar_chart(reg_df[["Pts / Entry"]])

# ---------------------------------------------------------------------------
# Tab 4: Full 21-Year Grid & Player Trends
# ---------------------------------------------------------------------------
with tab_grid:
    st.subheader("Player Career Trend vs. Pool Average", divider=True)
    player_names = [r["Player"] for r in full_leaderboard]
    selected_player = st.selectbox(
        "Choose a Player",
        options=player_names,
        key="history_trend_player",
    )
    player_trend = history.build_player_trend(
        data, selected_player, include_samples=include_samples
    )
    if player_trend:
        pt_df = pd.DataFrame(player_trend)
        pt_df["Year"] = pt_df["Year"].astype(str)
        pt_df = pt_df.set_index("Year")
        st.line_chart(pt_df)

    st.subheader(f"Complete {min(years)}–{max(years)} Score Matrix", divider=True)
    grid_rows = history.build_year_grid(data, include_samples=include_samples)
    grid_df = pd.DataFrame(grid_rows).set_index("Player")
    st.dataframe(grid_df, use_container_width=True)

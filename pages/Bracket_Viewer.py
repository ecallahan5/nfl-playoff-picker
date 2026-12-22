"""Streamlit page for viewing all brackets, pick popularity, and player spotlights."""

from __future__ import annotations

import pandas as pd
import streamlit as st

import bracket
import lookups
import season
import sheets
import ui

st.set_page_config(
    page_title="Bracket Viewer",
    layout="wide",
)

active = ui.select_season_sidebar()
year = active["year"]
seeds = active["seeds"]
results = active["results"]
scoring = active["scoring"]
sb_name = active["super_bowl_name"]

label_suffix = "" if year == season.SEASON_YEAR else " (Archive)"
st.title(f"{year} Bracket Viewer & Pick Popularity{label_suffix}")

entries = sheets.load_season_entries(active)
if not entries:
    msg = f"No entries have been submitted yet for {year}."
    if year == season.SEASON_YEAR and season.ARCHIVED_SEASONS:
        latest_archive = max(season.ARCHIVED_SEASONS.keys())
        msg += f" Switch to **{latest_archive} (Archive)** in the sidebar to explore last season's brackets!"
    st.info(msg)
    st.stop()

has_pb = bracket.has_pro_bowl(scoring)
active_pick_columns = bracket.pick_columns_for_season(scoring)

norm_results = bracket.normalize_results(results, seeds)
eliminated_teams = bracket.get_eliminated_teams(results, seeds)
scored_rows = bracket.score_entries(entries, results, scoring, seeds)

tab_popularity, tab_matrix, tab_spotlight = st.tabs(
    ["Pick Popularity", "All Brackets Matrix", "Player Spotlight"]
)

# ---------------------------------------------------------------------------
# Tab 1: Pick Popularity
# ---------------------------------------------------------------------------
with tab_popularity:
    st.subheader(f"{sb_name} Champion Picks", divider=True)
    sb_pop = bracket.compute_pick_popularity(entries, [bracket.SUPER_BOWL_COLUMN])
    if sb_pop:
        top_pick = sb_pop[0]
        chart_col, info_col = st.columns([3, 1])
        with chart_col:
            sb_df = pd.DataFrame(sb_pop).set_index("Pick")
            st.bar_chart(sb_df["Count"])
            st.dataframe(
                sb_df.rename(columns={"Pct": "% of Pool"}),
                use_container_width=True,
            )
        with info_col:
            st.caption("Most Popular Champion Pick")
            helmet = lookups.get_helmet_url(top_pick["Pick"])
            if helmet:
                st.image(helmet, width=140)
            st.metric(
                top_pick["Pick"],
                f"{top_pick['Pct']}%",
                f"{top_pick['Count']} of {len(entries)} entries",
            )

    st.subheader("Conference Champion Picks", divider=True)
    col_afc, col_nfc = st.columns(2)
    for conf_col_name, ui_col, title in (
        ("AFC", col_afc, "AFC Champion Picks"),
        ("NFC", col_nfc, "NFC Champion Picks"),
    ):
        with ui_col:
            st.markdown(f"**{title}**")
            conf_pop = bracket.compute_pick_popularity(entries, [conf_col_name])
            if conf_pop:
                conf_df = pd.DataFrame(conf_pop).set_index("Pick")
                st.bar_chart(conf_df["Count"])
                st.dataframe(
                    conf_df.rename(columns={"Pct": "% of Pool"}),
                    use_container_width=True,
                )

    st.subheader("Round-by-Round Consensus", divider=True)
    if has_pb:
        c_wc, c_div, c_pb = st.columns([2, 2, 1])
    else:
        c_wc, c_div = st.columns(2)
        c_pb = None

    with c_wc:
        st.markdown("**Wild Card Most Picked**")
        wc_pop = bracket.compute_pick_popularity(entries, bracket.WC_COLUMNS)
        if wc_pop:
            st.dataframe(
                pd.DataFrame(wc_pop).set_index("Pick").rename(columns={"Pct": "% of Pool"}),
                use_container_width=True,
            )
    with c_div:
        st.markdown("**Divisional Most Picked**")
        div_pop = bracket.compute_pick_popularity(entries, bracket.DIV_COLUMNS)
        if div_pop:
            st.dataframe(
                pd.DataFrame(div_pop).set_index("Pick").rename(columns={"Pct": "% of Pool"}),
                use_container_width=True,
            )
    if c_pb is not None:
        with c_pb:
            st.markdown("**Pro Bowl Split**")
            pb_pop = bracket.compute_pick_popularity(entries, [bracket.PRO_BOWL_COLUMN])
            if pb_pop:
                st.dataframe(
                    pd.DataFrame(pb_pop).set_index("Pick").rename(columns={"Pct": "% of Pool"}),
                    use_container_width=True,
                )

# ---------------------------------------------------------------------------
# Tab 2: All Brackets Matrix (color-coded)
# ---------------------------------------------------------------------------
with tab_matrix:
    st.caption(
        "Color key: **Green** = Correct pick · **Red** = Wrong / Eliminated · **Neutral** = Pending"
    )

    paired_entries = []
    for idx, entry in enumerate(entries):
        entry_score = bracket.score_entry(entry, norm_results, scoring)
        entry_max = bracket.compute_max_possible(
            entry,
            results,
            scoring,
            seeds,
            normalized_results=norm_results,
            eliminated_teams=eliminated_teams,
        )
        paired_entries.append((entry_score["Total"], entry_max, entry_score["Name"].lower(), idx, entry, entry_score))
    paired_entries.sort(key=lambda item: (-item[0], -item[1], item[2], item[3]))

    matrix_rows = []
    for total, max_pts, _, _, entry, entry_score in paired_entries:
        matrix_row = {
            "Name": entry_score["Name"],
            "Total": total,
            "Max": max_pts,
        }
        for col in active_pick_columns:
            matrix_row[col] = str(entry.get(col, "")).strip()
        matrix_rows.append(matrix_row)

    # Keep default unique RangeIndex so pandas 1.5 Styler works even if duplicate names exist
    matrix_df = pd.DataFrame(matrix_rows)

    def _style_column(series: pd.Series) -> list[str]:
        col_name = str(series.name)
        styles: list[str] = []
        for val in series:
            status = bracket.evaluate_pick_status(
                col_name,
                val,
                results,
                seeds,
                normalized_results=norm_results,
                eliminated_teams=eliminated_teams,
            )
            if status == "correct":
                styles.append("background-color: rgba(46, 204, 113, 0.28)")
            elif status == "wrong":
                styles.append("background-color: rgba(231, 76, 60, 0.24)")
            else:
                styles.append("")
        return styles

    pick_cols = [c for c in active_pick_columns if c in matrix_df.columns]
    styled_matrix = matrix_df.style.apply(_style_column, subset=pick_cols)
    st.dataframe(styled_matrix, use_container_width=True, hide_index=True)

# ---------------------------------------------------------------------------
# Tab 3: Player Spotlight
# ---------------------------------------------------------------------------
with tab_spotlight:
    spotlight_options: list[str] = []
    name_counts: dict[str, int] = {}
    spotlight_lookup: dict[str, tuple[dict, dict]] = {}

    for row, (_, _, _, _, entry, _) in zip(scored_rows, paired_entries):
        base_name = row["Name"] or "(Unnamed)"
        name_counts[base_name] = name_counts.get(base_name, 0) + 1
        display_name = (
            base_name
            if name_counts[base_name] == 1
            else f"{base_name} (#{name_counts[base_name]})"
        )
        spotlight_options.append(display_name)
        spotlight_lookup[display_name] = (entry, row)

    selected_player = st.selectbox(
        "Inspect a Participant's Bracket",
        options=spotlight_options,
        key=f"viewer_player_{year}",
    )

    player_entry, player_score = spotlight_lookup[selected_player]

    p1, p2, p3, p4 = st.columns(4)
    p1.metric("Current Points", player_score["Total"])
    p2.metric("Max Possible", player_score["Max Possible"])
    p3.metric("Status", player_score["Status"])
    sb_pick = str(player_entry.get("SB", "")).strip()
    p4.metric(f"{sb_name} Pick", sb_pick or "—")

    st.divider()

    icon_map = {"correct": "✅", "wrong": "❌", "pending": "⏳", "empty": "—"}

    def _render_round_picks(title: str, columns: tuple[str, ...]) -> None:
        st.markdown(f"**{title}**")
        for col in columns:
            val = str(player_entry.get(col, "")).strip()
            status = bracket.evaluate_pick_status(
                col,
                val,
                results,
                seeds,
                normalized_results=norm_results,
                eliminated_teams=eliminated_teams,
            )
            st.write(f"{icon_map[status]} {val or '—'}")

    left_col, mid_col, right_col = st.columns([2, 2, 1.5])
    with left_col:
        _render_round_picks("Wild Card Picks", bracket.WC_COLUMNS)
    with mid_col:
        _render_round_picks("Divisional Picks", bracket.DIV_COLUMNS)
        _render_round_picks("Conference Champions", bracket.CONF_COLUMNS)
        if has_pb:
            _render_round_picks("Pro Bowl", (bracket.PRO_BOWL_COLUMN,))
    with right_col:
        _render_round_picks(f"{sb_name} Champion", (bracket.SUPER_BOWL_COLUMN,))
        helmet_url = lookups.get_helmet_url(sb_pick)
        if helmet_url:
            st.image(helmet_url, width=160)

"""Dynamic playoff scenario simulator driven by the selected season's results."""

from __future__ import annotations

from typing import Any

import pandas as pd
import streamlit as st

import bracket
import lookups
import season
import sheets
import ui

st.set_page_config(
    page_title="Scenario Simulator",
    layout="wide",
)

active = ui.select_season_sidebar()
year = active["year"]
seeds = active["seeds"]
results = active["results"]
scoring = active["scoring"]
sb_name = active["super_bowl_name"]

st.title(f"Let's Play What If! ({year})")
st.caption("Choose different outcomes for the remaining playoff games to see who will win!")

entries = sheets.load_season_entries(active)
if not entries:
    msg = f"No entries have been submitted yet for {year}."
    if year == season.SEASON_YEAR and season.ARCHIVED_SEASONS:
        latest_archive = max(season.ARCHIVED_SEASONS.keys())
        msg += f" Switch to **{latest_archive} (Archive)** in the sidebar to simulate last season's pool!"
    st.info(msg)
    st.stop()

season_complete = bracket.is_season_complete(results, seeds, scoring)

simulate_from_scratch = False
if season_complete:
    st.info(f"All {year} playoff games are complete! Showing final standings below.")
    simulate_from_scratch = st.checkbox(
        "Simulate the full bracket from scratch instead",
        key=f"sim_scratch_{year}",
    )

base_results: dict[str, Any] = (
    {
        "AFC": {"wc": [], "div": [], "conf": None},
        "NFC": {"wc": [], "div": [], "conf": None},
        "pro_bowl": None,
        "super_bowl": None,
    }
    if simulate_from_scratch
    else results
)

# ---------------------------------------------------------------------------
# 1. Wild Card Round
# ---------------------------------------------------------------------------
decided_wc = {
    conf: bracket.get_decided_conference_winners(base_results, conf, "wc", seeds)
    for conf in ("AFC", "NFC")
}
wc_matchups = {
    conf: bracket.get_wild_card_matchups(conf, seeds)
    for conf in ("AFC", "NFC")
}
wc_undecided = {
    conf: [
        (idx, matchup)
        for idx, matchup in enumerate(wc_matchups[conf], start=1)
        if bracket.find_decided_winner(matchup, decided_wc[conf]) is None
    ]
    for conf in ("AFC", "NFC")
}

sim_wc: dict[str, list[str | None]] = {"AFC": [], "NFC": []}

if wc_undecided["AFC"] or wc_undecided["NFC"]:
    st.divider()
    st.subheader("Wild Card Round", divider=True)
    col_afc, col_nfc = st.columns(2)
    for conf, col in (("AFC", col_afc), ("NFC", col_nfc)):
        with col:
            st.image(lookups.CONF_LOGOS[conf], width=100)
            for idx, matchup in enumerate(wc_matchups[conf], start=1):
                locked = bracket.find_decided_winner(matchup, decided_wc[conf])
                if locked:
                    sim_wc[conf].append(locked)
                else:
                    choice = st.selectbox(
                        f"{conf} Wild Card {idx}",
                        matchup,
                        index=None,
                        placeholder="Who Wins?",
                        key=f"sim_{year}_{conf}_wc_{idx}",
                    )
                    sim_wc[conf].append(choice)
else:
    for conf in ("AFC", "NFC"):
        sim_wc[conf] = [
            bracket.find_decided_winner(matchup, decided_wc[conf])
            for matchup in wc_matchups[conf]
        ]

# ---------------------------------------------------------------------------
# 2. Divisional Round
# ---------------------------------------------------------------------------
decided_div = {
    conf: bracket.get_decided_conference_winners(base_results, conf, "div", seeds)
    for conf in ("AFC", "NFC")
}
div_matchups = {
    conf: bracket.get_divisional_matchups(conf, sim_wc[conf], seeds)
    for conf in ("AFC", "NFC")
}

div_needs_input = any(
    div_matchups[conf] is None
    or any(
        bracket.find_decided_winner(m, decided_div[conf]) is None
        for m in div_matchups[conf]
    )
    for conf in ("AFC", "NFC")
)

sim_div: dict[str, list[str | None]] = {"AFC": [None, None], "NFC": [None, None]}

if div_needs_input:
    st.divider()
    st.subheader("Divisional Round", divider=True)
    cols = st.columns(4)
    col_positions = {"AFC": (cols[0], cols[1]), "NFC": (cols[2], cols[3])}

    for conf in ("AFC", "NFC"):
        matchups = div_matchups[conf]
        if matchups is None:
            with col_positions[conf][0]:
                st.caption(f"Choose {conf} Wild Card winners first.")
            continue

        resolved: list[str | None] = []
        for idx, (matchup, col) in enumerate(zip(matchups, col_positions[conf]), start=1):
            locked = bracket.find_decided_winner(matchup, decided_div[conf])
            with col:
                if locked:
                    st.caption(f"{conf} Divisional {idx} (Final)")
                    st.write(f"**{locked}**")
                    resolved.append(locked)
                else:
                    choice = st.selectbox(
                        f"{conf} Divisional {idx}",
                        matchup,
                        index=None,
                        placeholder="Who Wins?",
                        key=f"sim_{year}_{conf}_div_{idx}",
                    )
                    resolved.append(choice)
        sim_div[conf] = resolved
else:
    for conf in ("AFC", "NFC"):
        sim_div[conf] = [
            bracket.find_decided_winner(matchup, decided_div[conf])
            for matchup in div_matchups[conf] or []
        ]

# ---------------------------------------------------------------------------
# 3. Conference Championship Round
# ---------------------------------------------------------------------------
decided_conf = {
    conf: bracket.get_decided_conference_winners(base_results, conf, "conf", seeds)
    for conf in ("AFC", "NFC")
}
conf_matchups = {
    conf: bracket.get_conference_matchup(sim_div[conf])
    for conf in ("AFC", "NFC")
}
conf_locked = {
    conf: (
        bracket.find_decided_winner(conf_matchups[conf], decided_conf[conf])
        if conf_matchups[conf]
        else None
    )
    for conf in ("AFC", "NFC")
}

sim_conf: dict[str, str | None] = dict(conf_locked)

if conf_locked["AFC"] is None or conf_locked["NFC"] is None:
    st.divider()
    st.subheader("Conference Championship Round", divider=True)
    hlmt_a1, pick_a, hlmt_a2, hlmt_n1, pick_n, hlmt_n2 = st.columns(6)
    layout = {
        "AFC": (hlmt_a1, pick_a, hlmt_a2),
        "NFC": (hlmt_n1, pick_n, hlmt_n2),
    }

    for conf, (c_left, c_mid, c_right) in layout.items():
        matchup = conf_matchups[conf]
        if conf_locked[conf]:
            with c_mid:
                st.caption(f"{conf} Champion (Final)")
                helmet_url = lookups.get_helmet_url(conf_locked[conf])
                if helmet_url:
                    st.image(helmet_url)
                st.write(f"**{conf_locked[conf]}**")
        elif matchup is None:
            with c_mid:
                st.caption(f"Choose {conf} Divisional winners first.")
        else:
            away, home = matchup
            with c_left:
                away_helmet = lookups.get_helmet_url(away)
                if away_helmet:
                    st.image(away_helmet)
            with c_mid:
                sim_conf[conf] = st.selectbox(
                    f"{conf} Championship",
                    (away, home),
                    index=None,
                    placeholder="Who Wins?",
                    key=f"sim_{year}_{conf}_champ",
                )
            with c_right:
                home_helmet = lookups.get_helmet_url(home)
                if home_helmet:
                    st.image(home_helmet)

# ---------------------------------------------------------------------------
# 4. Pro Bowl Games
# ---------------------------------------------------------------------------
locked_pb = base_results.get("pro_bowl")
sim_pb: str | None = str(locked_pb).strip().upper() if locked_pb else None

if scoring.get("pro", 1) > 0 and sim_pb not in ("AFC", "NFC"):
    st.divider()
    st.subheader("Pro Bowl Games", divider=True)
    img_aa, _, pb_col, _, img_nn = st.columns(5)
    with img_aa:
        st.image(lookups.AFC_LOGO)
    with pb_col:
        sim_pb = st.selectbox(
            "Pro Bowl Winner",
            ("AFC", "NFC"),
            index=None,
            placeholder="Who Wins?",
            key=f"sim_{year}_pro_bowl",
        )
    with img_nn:
        st.image(lookups.NFC_LOGO)

# ---------------------------------------------------------------------------
# 5. Super Bowl
# ---------------------------------------------------------------------------
locked_sb = bracket.slug_to_seed_label(base_results.get("super_bowl"), seeds)
sim_sb: str | None = locked_sb

if sim_sb is None:
    st.divider()
    st.subheader(sb_name, divider=True)
    sb_matchup = bracket.get_super_bowl_matchup(sim_conf["AFC"], sim_conf["NFC"])
    img_afc_champ, _, sb_col, _, img_nfc_champ = st.columns(5)

    with img_afc_champ:
        afc_helmet = lookups.get_helmet_url(sim_conf["AFC"])
        if afc_helmet:
            st.image(afc_helmet)
        else:
            st.caption("Choose AFC Champion")

    with sb_col:
        if sb_matchup is None:
            st.caption("Choose both Conference Champions first.")
        else:
            sim_sb = st.selectbox(
                f"{sb_name} Winner",
                sb_matchup,
                index=None,
                placeholder="Who Wins?",
                key=f"sim_{year}_super_bowl",
            )

    with img_nfc_champ:
        nfc_helmet = lookups.get_helmet_url(sim_conf["NFC"])
        if nfc_helmet:
            st.image(nfc_helmet)
        else:
            st.caption("Choose NFC Champion")

# ---------------------------------------------------------------------------
# Simulated Standings
# ---------------------------------------------------------------------------
st.divider()
st.subheader("Simulated Standings", divider=True)
st.caption("If the above scenario comes true, here are the standings:")

simulated_results: dict[str, Any] = {
    "AFC": {
        "wc": [w for w in sim_wc["AFC"] if w],
        "div": [w for w in sim_div["AFC"] if w],
        "conf": sim_conf["AFC"],
    },
    "NFC": {
        "wc": [w for w in sim_wc["NFC"] if w],
        "div": [w for w in sim_div["NFC"] if w],
        "conf": sim_conf["NFC"],
    },
    "pro_bowl": sim_pb,
    "super_bowl": sim_sb,
}

sim_rows = bracket.score_simulated_entries(
    entries,
    results,
    simulated_results,
    scoring,
    seeds,
)
sim_standings = pd.DataFrame(sim_rows).set_index("Name")
st.dataframe(sim_standings, use_container_width=True)

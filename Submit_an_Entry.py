"""Main Streamlit page for submitting NFL playoff bracket entries."""

from __future__ import annotations

import streamlit as st

import bracket
import lookups
import season
import sheets

st.set_page_config(
    page_title=f"{season.SEASON_YEAR} Playoff Picker",
    layout="wide",
)

st.title(f"{season.SEASON_YEAR} Playoff Picker")
st.divider()

if not season.ENTRIES_OPEN:
    closed_msg = getattr(
        season,
        "CLOSED_MESSAGE",
        "Entries are closed. Good luck!",
    )
    st.info(
        f"{closed_msg} "
        "Use the sidebar to check **Live Standings**, **Bracket Viewer**, "
        "or try the **Scenario Simulator**."
    )
    st.stop()

existing_entries = sheets.load_entries()

st.header("What is your name?", divider=True)
name = st.text_input("Name", placeholder="Enter your name")

duplicate_name = bracket.find_duplicate_name(name, existing_entries)
if duplicate_name:
    st.warning(
        f"An entry under **{duplicate_name}** already exists for {season.SEASON_YEAR}. "
        "Consider adding a last initial or nickname to avoid duplicates."
    )

# ---------------------------------------------------------------------------
# 1. Wild Card Picks
# ---------------------------------------------------------------------------
st.subheader("1. Wild Card Picks", divider=True)

afc_wc_picks: list[str | None] = []
nfc_wc_picks: list[str | None] = []

with st.expander("Choose Your Wild Card Winners First", expanded=True):
    _, col_wca, _, col_wcn, _ = st.columns([0.5, 2, 0.5, 2, 0.5])

    with col_wca:
        st.subheader("AFC Wild Card Games")
        st.image(lookups.AFC_LOGO)
        for idx, matchup in enumerate(bracket.get_wild_card_matchups("AFC"), start=1):
            pick = st.selectbox(
                f"AFC Wild Card {idx}",
                matchup,
                index=None,
                placeholder="Who Wins?",
                key=f"entry_afc_wc_{idx}",
            )
            afc_wc_picks.append(pick)

    with col_wcn:
        st.subheader("NFC Wild Card Games")
        st.image(lookups.NFC_LOGO)
        for idx, matchup in enumerate(bracket.get_wild_card_matchups("NFC"), start=1):
            pick = st.selectbox(
                f"NFC Wild Card {idx}",
                matchup,
                index=None,
                placeholder="Who Wins?",
                key=f"entry_nfc_wc_{idx}",
            )
            nfc_wc_picks.append(pick)

# ---------------------------------------------------------------------------
# 2. Divisional Round Picks
# ---------------------------------------------------------------------------
st.subheader("2. Divisional Round Picks", divider=True)

afc_div_picks: list[str | None] = [None, None]
nfc_div_picks: list[str | None] = [None, None]

afc_div_matchups = bracket.get_divisional_matchups("AFC", afc_wc_picks)
nfc_div_matchups = bracket.get_divisional_matchups("NFC", nfc_wc_picks)

with st.expander("Choose Your Divisional Round Winners Second", expanded=True):
    _, col_diva, _, col_divn, _ = st.columns([0.5, 2, 0.5, 2, 0.5])

    with col_diva:
        st.subheader("AFC Divisional Games")
        st.image(lookups.AFC_LOGO)
        if afc_div_matchups is None:
            st.caption("Choose all 3 AFC Wild Card winners first.")
        else:
            afc_div_picks = [
                st.selectbox(
                    f"AFC Divisional {idx}",
                    matchup,
                    index=None,
                    placeholder="Who Wins?",
                    key=f"entry_afc_div_{idx}",
                )
                for idx, matchup in enumerate(afc_div_matchups, start=1)
            ]

    with col_divn:
        st.subheader("NFC Divisional Games")
        st.image(lookups.NFC_LOGO)
        if nfc_div_matchups is None:
            st.caption("Choose all 3 NFC Wild Card winners first.")
        else:
            nfc_div_picks = [
                st.selectbox(
                    f"NFC Divisional {idx}",
                    matchup,
                    index=None,
                    placeholder="Who Wins?",
                    key=f"entry_nfc_div_{idx}",
                )
                for idx, matchup in enumerate(nfc_div_matchups, start=1)
            ]

# ---------------------------------------------------------------------------
# 3. Conference Championship Picks
# ---------------------------------------------------------------------------
st.subheader("3. Conference Championship Picks", divider=True)

afc_conf_matchup = bracket.get_conference_matchup(afc_div_picks)
nfc_conf_matchup = bracket.get_conference_matchup(nfc_div_picks)
afc_champ_pick: str | None = None
nfc_champ_pick: str | None = None

with st.expander("Choose Your Conference Champions Third", expanded=True):
    _, col_confa, _, col_confn, _ = st.columns([0.5, 2, 0.5, 2, 0.5])

    with col_confa:
        st.subheader("AFC Championship Game")
        st.image(lookups.AFC_LOGO)
        if afc_conf_matchup is None:
            st.caption("Choose both AFC Divisional winners first.")
        else:
            afc_champ_pick = st.selectbox(
                "AFC Champion",
                afc_conf_matchup,
                index=None,
                placeholder="Who Wins?",
                key="entry_afc_champ",
            )

    with col_confn:
        st.subheader("NFC Championship Game")
        st.image(lookups.NFC_LOGO)
        if nfc_conf_matchup is None:
            st.caption("Choose both NFC Divisional winners first.")
        else:
            nfc_champ_pick = st.selectbox(
                "NFC Champion",
                nfc_conf_matchup,
                index=None,
                placeholder="Who Wins?",
                key="entry_nfc_champ",
            )

# ---------------------------------------------------------------------------
# 4. Pro Bowl Games Pick (only shown when enabled in season.SCORING)
# ---------------------------------------------------------------------------
include_pro_bowl = bracket.has_pro_bowl(season.SCORING)
pro_bowl_pick: str | None = None
next_step = 4

if include_pro_bowl:
    st.subheader(f"{next_step}. Pro Bowl Games Pick", divider=True)
    with st.expander("Choose Your Pro Bowl Games Winner", expanded=True):
        _, col_pb, _ = st.columns([1, 2, 1])
        with col_pb:
            st.subheader("Pro Bowl Games")
            st.image(lookups.PRO_BOWL_LOGO)
            pro_bowl_pick = st.selectbox(
                "Pro Bowl Games Winner",
                ("NFC", "AFC"),
                index=None,
                placeholder="Who Wins?",
                key="entry_pro_bowl",
            )
    next_step += 1

# ---------------------------------------------------------------------------
# Super Bowl Pick
# ---------------------------------------------------------------------------
st.subheader(f"{next_step}. {season.SUPER_BOWL_NAME} Pick", divider=True)
next_step += 1

sb_matchup = bracket.get_super_bowl_matchup(afc_champ_pick, nfc_champ_pick)
super_bowl_pick: str | None = None

with st.expander(f"Choose Your {season.SUPER_BOWL_NAME} Champion", expanded=True):
    _, col_sb, _ = st.columns([1, 2, 1])
    with col_sb:
        st.subheader(season.SUPER_BOWL_NAME)
        st.image(season.SUPER_BOWL_LOGO)
        if sb_matchup is None:
            st.caption("Choose both Conference Champions first.")
        else:
            super_bowl_pick = st.selectbox(
                f"{season.SUPER_BOWL_NAME} Winner",
                (sb_matchup[1], sb_matchup[0]),
                index=None,
                placeholder="Who Wins?",
                key="entry_super_bowl",
            )

# ---------------------------------------------------------------------------
# Review & Submit
# ---------------------------------------------------------------------------
st.subheader(f"{next_step}. Submit Your Bracket!", divider=True)

picks: dict[str, str | None] = {
    "WC1": afc_wc_picks[0],
    "WC2": afc_wc_picks[1],
    "WC3": afc_wc_picks[2],
    "WC4": nfc_wc_picks[0],
    "WC5": nfc_wc_picks[1],
    "WC6": nfc_wc_picks[2],
    "D1": afc_div_picks[0],
    "D2": afc_div_picks[1],
    "D3": nfc_div_picks[0],
    "D4": nfc_div_picks[1],
    "AFC": afc_champ_pick,
    "NFC": nfc_champ_pick,
    "SB": super_bowl_pick,
}
if include_pro_bowl:
    picks["PB"] = pro_bowl_pick

validation_errors = bracket.validate_submission(name, picks, season.SCORING)

with st.expander("Check Your Picks and Send Them!", expanded=True):
    if validation_errors:
        st.warning("Finish your picks before submitting:")
        for err in validation_errors:
            st.write(f"- {err}")
    else:
        col_picks, col_submit = st.columns(2)

        with col_picks:
            st.subheader("AFC Wild Card Picks")
            for key in ("WC1", "WC2", "WC3"):
                st.write(picks[key])

            st.subheader("NFC Wild Card Picks")
            for key in ("WC4", "WC5", "WC6"):
                st.write(picks[key])

            st.subheader("AFC Divisional Round Picks")
            for key in ("D1", "D2"):
                st.write(picks[key])

            st.subheader("NFC Divisional Round Picks")
            for key in ("D3", "D4"):
                st.write(picks[key])

            st.subheader("Conference Champion Picks")
            st.write(f"AFC: {picks['AFC']}")
            st.write(f"NFC: {picks['NFC']}")

            if include_pro_bowl:
                st.subheader("Pro Bowl Pick")
                st.write(picks["PB"])

        with col_submit:
            st.subheader(f"{season.SUPER_BOWL_NAME} Pick")
            _, helmet_col, _ = st.columns(3)
            helmet_url = lookups.get_helmet_url(picks["SB"])
            with helmet_col:
                if helmet_url:
                    st.image(helmet_url)
                st.write(picks["SB"])

            allow_duplicate = True
            if duplicate_name:
                allow_duplicate = st.checkbox(
                    f"Submit another entry under '{duplicate_name}' anyway",
                    key="confirm_duplicate_submission",
                )

            already_submitted = st.session_state.get("last_submitted_name") == name.strip()
            if already_submitted:
                st.success(f"Picks already submitted for {name.strip()}!")

            submit_disabled = (not allow_duplicate) or already_submitted
            if st.button(
                "Submit Your Picks!",
                type="primary",
                use_container_width=True,
                disabled=submit_disabled,
            ):
                final_picks = {k: str(v) for k, v in picks.items()}
                with st.spinner("Submitting your bracket..."):
                    sheets.append_entry(name, final_picks)
                st.session_state["last_submitted_name"] = name.strip()
                st.success(f"Picks submitted successfully for {name.strip()}!")
                st.toast(f"Your {season.SUPER_BOWL_NAME} bracket has been recorded!", icon="✅")

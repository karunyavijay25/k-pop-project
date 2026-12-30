"""K-Momentum Intelligence — Main Streamlit Application."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from src.analytics import compute_artist_leaderboard, compute_chart_spells
from src.data_loader import DataQualityReport, load_and_clean_data
from src.pages import (
    render_content_analysis,
    render_executive_overview,
    render_fandom_leaderboard,
    render_momentum_analysis,
    render_reentry_intelligence,
    render_research_reports,
    render_statistical_insights,
    render_sustainability,
)
from src.theme import inject_custom_css, render_brand_logo

DEFAULT_DATA_PATH = Path(__file__).parent / "data" / "south_korea_top50.csv"

NAV_ITEMS = {
    "◈  Executive Overview": "Executive Overview",
    "↺  Chart Re-entry": "Chart Re-entry",
    "⚡  Momentum Analysis": "Momentum Analysis",
    "◷  Sustainability": "Sustainability",
    "♫  Content Analysis": "Content Analysis",
    "★  Fandom Intelligence": "Fandom Intelligence",
    "∑  Statistical Insights": "Statistical Insights",
    "⎙  Research Reports": "Research Reports",
}


@st.cache_data(show_spinner="Validating and analyzing uploaded dataset...")
def get_processed_data(file_bytes: bytes) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, DataQualityReport]:
    import io

    df, report = load_and_clean_data(io.BytesIO(file_bytes))
    spells, song_summary = compute_chart_spells(df)
    artist_df = compute_artist_leaderboard(song_summary)
    return df, spells, song_summary, artist_df, report


def main() -> None:
    st.set_page_config(
        page_title="K-Momentum Intelligence",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_custom_css()

    with st.sidebar:
        render_brand_logo()

        uploaded = st.file_uploader(
            "Import dataset",
            type=["csv"],
            help="Upload a South Korea Top 50 CSV file.",
            key="csv_uploader",
        )
        if uploaded is not None:
            st.session_state["uploaded_file_bytes"] = uploaded.getvalue()
            st.session_state["uploaded_file_name"] = uploaded.name
        else:
            st.session_state["uploaded_file_bytes"] = None
            st.session_state["uploaded_file_name"] = None

        file_bytes = st.session_state.get("uploaded_file_bytes")
        file_name = st.session_state.get("uploaded_file_name")
        if file_name:
            st.caption(f"Active: {file_name}")

        df = pd.DataFrame()
        spells = pd.DataFrame()
        song_summary = pd.DataFrame()
        artist_df = pd.DataFrame()
        quality_report = DataQualityReport()

        if file_bytes is not None:
            try:
                df, spells, song_summary, artist_df, quality_report = get_processed_data(file_bytes)
            except Exception as exc:
                st.error(f"Invalid CSV file: {exc}")
                df = pd.DataFrame()
                spells = pd.DataFrame()
                song_summary = pd.DataFrame()
                artist_df = pd.DataFrame()
                quality_report = DataQualityReport()

        if "active_page" not in st.session_state:
            st.session_state["active_page"] = "Executive Overview"

        for label, target in NAV_ITEMS.items():
            is_active = st.session_state["active_page"] == target
            if st.button(
                label,
                key=f"nav_{target}",
                type="primary" if is_active else "secondary",
                use_container_width=True,
            ):
                st.session_state["active_page"] = target
                st.rerun()

        page = st.session_state["active_page"]

        st.markdown("<hr style='margin: 12px 0; border-color: #292B39;'>", unsafe_allow_html=True)
        st.markdown(
            "<div style='font-size: 0.72rem; font-weight: 600; text-transform: uppercase; "
            "letter-spacing: 0.06em; color: #9295A7; margin-bottom: 8px;'>Filters</div>",
            unsafe_allow_html=True,
        )

        has_data = not df.empty
        if st.button("Reset Filters", use_container_width=True, disabled=not has_data):
            for key in ["f_dates", "f_search", "f_artists", "f_min_re", "f_album", "f_explicit", "f_mom"]:
                st.session_state.pop(key, None)
            st.rerun()

        if has_data:
            min_date = df["date"].min().date()
            max_date = df["date"].max().date()
            date_range = st.date_input(
                "Date Range",
                value=(min_date, max_date),
                min_value=min_date,
                max_value=max_date,
                key="f_dates",
            )
            song_search = st.text_input("Song Search", placeholder="Type song title...", key="f_search")
            all_artists = sorted(song_summary["artist"].unique().tolist())
            selected_artists = st.multiselect("Artist Selection", all_artists, default=[], key="f_artists")

            max_re = int(song_summary["num_reentries"].max()) if not song_summary.empty else 0
            min_reentries = st.slider("Minimum Re-entry Count", 0, max(1, max_re), 0, key="f_min_re")

            album_types = sorted(song_summary["album_type"].unique().tolist())
            selected_albums = st.multiselect("Album Type", album_types, default=album_types, key="f_album")

            explicit_filter = st.selectbox("Explicit Content", ["All", "Clean Only", "Explicit Only"], key="f_explicit")
            mom_range = st.slider("Momentum Score Range", 0.0, 100.0, (0.0, 100.0), step=1.0, key="f_mom")
        else:
            st.date_input("Date Range", disabled=True)
            st.text_input("Song Search", placeholder="Upload CSV to enable", disabled=True)
            st.multiselect("Artist Selection", [], disabled=True)
            st.slider("Minimum Re-entry Count", 0, 10, 0, disabled=True)
            st.multiselect("Album Type", [], disabled=True)
            st.selectbox("Explicit Content", ["All"], disabled=True)
            st.slider("Momentum Score Range", 0.0, 100.0, (0.0, 100.0), disabled=True)

    if not has_data:
        f_df = df
        f_spells = spells
        f_songs = song_summary
        f_artist_df = artist_df
    else:
        # Apply filters
        start_d, end_d = (date_range[0], date_range[1]) if isinstance(date_range, tuple) and len(date_range) == 2 else (min_date, max_date)
        f_df = df[(df["date"].dt.date >= start_d) & (df["date"].dt.date <= end_d)]

        f_songs = song_summary.copy()
        if song_search.strip():
            f_songs = f_songs[f_songs["song"].str.contains(song_search.strip(), case=False, na=False)]
        if selected_artists:
            f_songs = f_songs[f_songs["artist"].isin(selected_artists)]
        if min_reentries > 0:
            f_songs = f_songs[f_songs["num_reentries"] >= min_reentries]
        if selected_albums:
            f_songs = f_songs[f_songs["album_type"].isin(selected_albums)]
        else:
            f_songs = f_songs.iloc[0:0]
        if explicit_filter == "Clean Only":
            f_songs = f_songs[~f_songs["is_explicit"]]
        elif explicit_filter == "Explicit Only":
            f_songs = f_songs[f_songs["is_explicit"]]

        valid_ids = set(f_songs["track_id"])
        f_spells = spells[
            (spells["track_id"].isin(valid_ids))
            & (spells["entry_date"].dt.date >= start_d)
            & (spells["entry_date"].dt.date <= end_d)
            & (spells["momentum_score"] >= mom_range[0])
            & (spells["momentum_score"] <= mom_range[1])
        ]
        valid_ids_after_mom = set(f_spells["track_id"])
        f_songs = f_songs[f_songs["track_id"].isin(valid_ids_after_mom)]
        f_df = f_df[f_df["track_id"].isin(valid_ids_after_mom)]
        f_artist_df = compute_artist_leaderboard(f_songs)

    # Route to selected page
    if page == "Executive Overview":
        render_executive_overview(f_df, f_spells, f_songs, f_artist_df, quality_report)
    elif page == "Chart Re-entry":
        render_reentry_intelligence(f_df, f_spells, f_songs)
    elif page == "Momentum Analysis":
        render_momentum_analysis(f_spells, f_songs)
    elif page == "Sustainability":
        render_sustainability(f_spells)
    elif page == "Content Analysis":
        render_content_analysis(f_spells, f_songs)
    elif page == "Fandom Intelligence":
        render_fandom_leaderboard(f_songs, f_artist_df)
    elif page == "Statistical Insights":
        render_statistical_insights(f_spells, f_songs)
    elif page == "Research Reports":
        render_research_reports(f_df, f_spells, f_songs, f_artist_df, quality_report)


if __name__ == "__main__":
    main()

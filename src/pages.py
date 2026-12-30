"""Dashboard page renderers for all 8 K-Momentum Intelligence modules."""

from __future__ import annotations

import io
from typing import Any

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.analytics import (
    compute_album_size_buckets,
    compute_artist_momentum_consistency,
    compute_correlation_matrix,
    compute_correlations,
    compute_duration_buckets,
    compute_first_entry_vs_reentry_summary,
    compute_monthly_comeback_trends,
    compute_reentry_tier,
    compute_survival_curve,
    compute_top10_retention_rate,
    detect_iqr_outliers,
    generate_research_summary,
    run_group_comparison,
)
from src.data_loader import DataQualityReport
from src.theme import (
    CHART_COLORS,
    CHART_HEIGHT_FULL,
    CHART_HEIGHT_GRID,
    PALETTE,
    render_kpi_card,
    render_page_header,
    render_section_header,
    render_song_card,
    style_plotly_fig,
)


def _empty_guard(df: pd.DataFrame, label: str = "records") -> bool:
    if df.empty:
        st.info("No dataset uploaded. Import a South Korea Top 50 CSV file to begin analysis.")
        return True
    return False


# ---------------------------------------------------------------------------
# 1. Executive Overview
# ---------------------------------------------------------------------------
def render_executive_overview(
    df: pd.DataFrame,
    spells: pd.DataFrame,
    song_summary: pd.DataFrame,
    artist_df: pd.DataFrame,
    quality_report: DataQualityReport,
) -> None:
    render_page_header("Executive Overview", "Market-wide comeback activity, re-entry volume, and top-performing tracks.")
    if df.empty:
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            render_kpi_card("Total Songs", "0", "0 chart appearances")
        with c2:
            render_kpi_card("Unique Artists", "0", "Awaiting dataset")
        with c3:
            render_kpi_card("Re-entry Events", "0", "0 songs")
        with c4:
            render_kpi_card("Average Momentum", "0", "M = 0.40R + 0.30P + 0.30S")
        st.markdown("<div style='height: 16px'></div>", unsafe_allow_html=True)
        st.info("No dataset uploaded. Import a South Korea Top 50 CSV file to begin analysis.")
        return

    reentries = spells[spells["is_reentry"]] if not spells.empty else pd.DataFrame()
    avg_mom = spells["momentum_score"].mean() if not spells.empty else 0.0
    most_re = song_summary.sort_values("num_reentries", ascending=False).iloc[0]
    top_mom = (
        reentries.sort_values("momentum_score", ascending=False).iloc[0]
        if not reentries.empty
        else spells.sort_values("momentum_score", ascending=False).iloc[0]
    )

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card("Total Songs", f"{len(song_summary):,}", f"{len(df):,} chart appearances")
    with c2:
        render_kpi_card("Unique Artists", f"{song_summary['artist'].nunique():,}", "South Korea Top 50")
    with c3:
        render_kpi_card("Total Re-entry Events", f"{len(reentries):,}", f"Across {(song_summary['num_reentries'] > 0).sum():,} songs")
    with c4:
        top10_rate = compute_top10_retention_rate(spells)
        render_kpi_card("Avg Momentum Score", f"{avg_mom:.1f} / 100", f"Top 10 peak rate: {top10_rate:.1f}%")

    st.markdown("<div style='height: 0.75rem'></div>", unsafe_allow_html=True)
    c5, c6 = st.columns(2)
    with c5:
        render_kpi_card(
            "Most Re-entered Song",
            f"{most_re['song']}",
            f"{most_re['artist']} · {int(most_re['num_reentries'])} re-entries",
        )
    with c6:
        render_kpi_card(
            "Highest Momentum Comeback",
            f"{top_mom['song']}",
            f"{top_mom['artist']} · Score {top_mom['momentum_score']:.1f}",
        )

    # Daily chart activity
    render_section_header("Market Activity & Comeback Volume", "Daily average playlist popularity alongside chart re-entry events.")
    daily = df.groupby("date").agg(
        tracks=("track_id", "count"),
        avg_pop=("popularity", "mean"),
    ).reset_index()
    reentry_daily = (
        reentries.groupby("entry_date").size().rename("reentries").reset_index().rename(columns={"entry_date": "date"})
        if not reentries.empty
        else pd.DataFrame(columns=["date", "reentries"])
    )
    daily = daily.merge(reentry_daily, on="date", how="left").fillna({"reentries": 0})

    fig_daily = go.Figure()
    fig_daily.add_trace(
        go.Scatter(
            x=daily["date"],
            y=daily["avg_pop"],
            name="Avg Popularity",
            line=dict(color=PALETTE["primary"], width=2),
            yaxis="y",
        )
    )
    fig_daily.add_trace(
        go.Bar(
            x=daily["date"],
            y=daily["reentries"],
            name="Re-entry Events",
            marker_color=PALETTE["secondary"],
            opacity=0.65,
            yaxis="y2",
        )
    )
    fig_daily.update_layout(
        yaxis=dict(title="Avg Popularity", gridcolor=PALETTE["border"]),
        yaxis2=dict(title="Re-entries", overlaying="y", side="right", showgrid=False),
    )
    st.plotly_chart(style_plotly_fig(fig_daily, "Daily Average Popularity vs. Re-entry Events", CHART_HEIGHT_FULL), use_container_width=True)

    monthly_df = compute_monthly_comeback_trends(spells)
    if not monthly_df.empty:
        fig_monthly = px.bar(
            monthly_df,
            x="month",
            y="spell_count",
            color="entry_type",
            barmode="group",
            color_discrete_map={"First Entry": PALETTE["secondary"], "Re-entry": PALETTE["primary"]},
            labels={"month": "Month", "spell_count": "Chart Spells", "entry_type": "Entry Type"},
        )
        st.plotly_chart(style_plotly_fig(fig_monthly, "Monthly Comeback Trends: First Entry vs. Re-entry", CHART_HEIGHT_GRID), use_container_width=True)

    col_l, col_r = st.columns([1.1, 1.2])
    with col_l:
        render_section_header("Top Comeback Artists", "Artists ranked by total chart re-entry volume.")
        top_art = artist_df.sort_values("total_reentries", ascending=False).head(10)
        if not top_art.empty:
            fig_art = px.bar(
                top_art.sort_values("total_reentries"),
                x="total_reentries",
                y="artist",
                orientation="h",
                color="avg_momentum_score",
                color_continuous_scale=["#22D3EE", "#A78BFA", "#F472B6"],
                labels={"total_reentries": "Total Re-entries", "artist": "", "avg_momentum_score": "Avg Momentum"},
            )
            st.plotly_chart(style_plotly_fig(fig_art, "Top 10 Artists by Re-entry Volume", CHART_HEIGHT_GRID), use_container_width=True)

    with col_r:
        render_section_header("Recent Comeback Highlights", "Latest chart re-entries and their peak ranks.")
        if not reentries.empty:
            recent = (
                reentries.sort_values("entry_date", ascending=False)
                .head(8)[["album_cover_url", "song", "artist", "entry_date", "peak_rank", "momentum_score"]]
                .copy()
            )
            recent["entry_date"] = recent["entry_date"].dt.strftime("%Y-%m-%d")
            st.dataframe(
                recent,
                column_config={
                    "album_cover_url": st.column_config.ImageColumn("Cover", width="small"),
                    "song": "Song",
                    "artist": "Artist",
                    "entry_date": "Re-entry Date",
                    "peak_rank": st.column_config.NumberColumn("Peak Rank", format="#%d"),
                    "momentum_score": st.column_config.NumberColumn("Momentum", format="%.1f"),
                },
                hide_index=True,
                use_container_width=True,
            )
        else:
            st.info("No re-entry events in the selected filter range.")

    render_section_header("High-Momentum Songs", "Tracks achieving the highest comeback momentum scores.")
    high_mom = song_summary.sort_values("max_momentum_score", ascending=False).head(6)
    hm_cols = st.columns(3)
    for idx, (_, row) in enumerate(high_mom.iterrows()):
        with hm_cols[idx % 3]:
            render_song_card(
                row.get("album_cover_url", ""),
                row["song"],
                f"{row['artist']} · Peak #{int(row['best_rank'])}",
                f"M {row['max_momentum_score']:.1f}",
            )


# ---------------------------------------------------------------------------
# 2. Chart Re-entry Intelligence
# ---------------------------------------------------------------------------
def render_reentry_intelligence(df: pd.DataFrame, spells: pd.DataFrame, song_summary: pd.DataFrame) -> None:
    render_page_header("Chart Re-entry Intelligence", "Track exit-and-return cycles, absence gaps, and song-level rank trajectories.")
    if _empty_guard(spells, "chart spells"):
        return

    reentries = spells[spells["is_reentry"]]
    c1, c2 = st.columns(2)
    with c1:
        dist = song_summary["num_reentries"].value_counts().sort_index().reset_index()
        dist.columns = ["num_reentries", "song_count"]
        fig_dist = px.bar(
            dist,
            x="num_reentries",
            y="song_count",
            color_discrete_sequence=[PALETTE["primary"]],
            labels={"num_reentries": "Number of Re-entries", "song_count": "Songs"},
        )
        st.plotly_chart(style_plotly_fig(fig_dist, "Re-entry Count Distribution", 340), use_container_width=True)

    with c2:
        if not reentries.empty:
            fig_gap = px.histogram(
                reentries,
                x="days_absent_before",
                nbins=25,
                color_discrete_sequence=[PALETTE["secondary"]],
                labels={"days_absent_before": "Days Absent Before Re-entry", "count": "Events"},
            )
            st.plotly_chart(style_plotly_fig(fig_gap, "Re-entry Gap Distribution (Days Absent)", 340), use_container_width=True)
        else:
            st.info("No re-entry gaps to display for current filters.")

    tier_df = compute_reentry_tier(song_summary)
    if not tier_df.empty:
        fig_tier = px.pie(
            tier_df,
            names="tier",
            values="song_count",
            hole=0.55,
            color_discrete_sequence=CHART_COLORS,
        )
        st.plotly_chart(style_plotly_fig(fig_tier, "Song Distribution by Comeback Frequency Tier", 340), use_container_width=True)

    st.markdown('<div class="section-header">Searchable Song-Level History & Timeline</div>', unsafe_allow_html=True)
    song_options = song_summary.sort_values(["num_reentries", "total_appearances"], ascending=False)
    labels = [f"{r['song']} — {r['artist']} ({int(r['num_reentries'])} re-entries)" for _, r in song_options.iterrows()]
    if labels:
        selected_idx = st.selectbox("Inspect Song Timeline", range(len(labels)), format_func=lambda i: labels[i])
        chosen_id = song_options.iloc[selected_idx]["track_id"]
        song_df = df[df["track_id"] == chosen_id].sort_values("date")
        song_spells = spells[spells["track_id"] == chosen_id].sort_values("spell_num")

        fig_tl = px.line(
            song_df,
            x="date",
            y="position",
            markers=True,
            color_discrete_sequence=[PALETTE["accent"]],
            labels={"date": "Date", "position": "Chart Rank"},
        )
        fig_tl.update_yaxes(autorange="reversed", range=[51, 0])
        st.plotly_chart(style_plotly_fig(fig_tl, f"Chart Rank Trajectory: {song_options.iloc[selected_idx]['song']}", 350), use_container_width=True)

        disp_spells = song_spells[["spell_num", "entry_type", "entry_date", "exit_date", "days_on_chart", "peak_rank", "days_absent_before", "momentum_score"]].copy()
        disp_spells["entry_date"] = disp_spells["entry_date"].dt.strftime("%Y-%m-%d")
        disp_spells["exit_date"] = disp_spells["exit_date"].dt.strftime("%Y-%m-%d")
        st.dataframe(disp_spells, hide_index=True, use_container_width=True)


# ---------------------------------------------------------------------------
# 3. Comeback Momentum Analysis
# ---------------------------------------------------------------------------
def render_momentum_analysis(spells: pd.DataFrame, song_summary: pd.DataFrame) -> None:
    render_page_header("Comeback Momentum Analysis", "Compare initial chart entries against re-entry spikes across rank and popularity.")
    if _empty_guard(spells, "chart spells"):
        return

    entry_summary = compute_first_entry_vs_reentry_summary(spells)
    if not entry_summary.empty:
        st.dataframe(entry_summary, hide_index=True, use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        fig_hist = px.histogram(
            spells,
            x="momentum_score",
            color="entry_type",
            barmode="overlay",
            nbins=25,
            color_discrete_map={"First Entry": PALETTE["secondary"], "Re-entry": PALETTE["primary"]},
            labels={"momentum_score": "Momentum Score (0-100)", "entry_type": "Entry Type"},
        )
        st.plotly_chart(style_plotly_fig(fig_hist, "Momentum Score Distribution: First Entry vs. Re-entry", 360), use_container_width=True)

    with c2:
        fig_box = px.box(
            spells,
            x="entry_type",
            y="peak_rank",
            color="entry_type",
            color_discrete_map={"First Entry": PALETTE["secondary"], "Re-entry": PALETTE["primary"]},
            labels={"entry_type": "", "peak_rank": "Peak Rank (Lower is Better)"},
        )
        fig_box.update_yaxes(autorange="reversed")
        st.plotly_chart(style_plotly_fig(fig_box, "Peak Position Comparison", 360), use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        fig_rank7 = px.scatter(
            spells,
            x="rank_movement_7d",
            y="momentum_score",
            color="entry_type",
            hover_data=["song", "artist", "peak_rank"],
            color_discrete_map={"First Entry": PALETTE["secondary"], "Re-entry": PALETTE["accent"]},
            labels={"rank_movement_7d": "7-Day Rank Improvement (+ = Climbed)", "momentum_score": "Momentum Score"},
        )
        st.plotly_chart(style_plotly_fig(fig_rank7, "7-Day Rank Movement vs. Momentum Score", 360), use_container_width=True)

    with c4:
        fig_pop = px.scatter(
            spells,
            x="popularity_change",
            y="momentum_score",
            color="entry_type",
            hover_data=["song", "artist", "popularity_growth_pct"],
            color_discrete_map={"First Entry": PALETTE["secondary"], "Re-entry": PALETTE["primary"]},
            labels={"popularity_change": "Popularity Change", "momentum_score": "Momentum Score"},
        )
        st.plotly_chart(style_plotly_fig(fig_pop, "Popularity Movement vs. Momentum Score", 360), use_container_width=True)

    st.markdown('<div class="section-header">Top Comeback Songs by Momentum Score</div>', unsafe_allow_html=True)
    reentries = spells[spells["is_reentry"]]
    top_table = (reentries if not reentries.empty else spells).sort_values("momentum_score", ascending=False).head(15)
    cols = ["album_cover_url", "song", "artist", "entry_type", "entry_date", "peak_rank", "rank_improvement", "popularity_change", "momentum_score"]
    tbl = top_table[cols].copy()
    tbl["entry_date"] = tbl["entry_date"].dt.strftime("%Y-%m-%d")
    st.dataframe(
        tbl,
        column_config={"album_cover_url": st.column_config.ImageColumn("Cover", width="small")},
        hide_index=True,
        use_container_width=True,
    )


# ---------------------------------------------------------------------------
# 4. Momentum Sustainability
# ---------------------------------------------------------------------------
def render_sustainability(spells: pd.DataFrame) -> None:
    render_page_header("Momentum Sustainability", "Evaluate post-comeback retention, rank decay speed, and chart volatility.")
    if _empty_guard(spells, "chart spells"):
        return

    if "is_right_censored" in spells.columns:
        censored_n = int(spells["is_right_censored"].sum())
        if censored_n > 0:
            st.markdown(
                f'<div class="disclaimer-box">Observation Window Note: {censored_n} active chart spell(s) '
                "extend to the final snapshot date (right-censored). Their full retention duration is not yet observed.</div>",
                unsafe_allow_html=True,
            )

    window = st.slider("Observation Window (Days)", min_value=7, max_value=90, value=30, step=1)
    surv = compute_survival_curve(spells, max_window=window)

    c1, c2 = st.columns(2)
    with c1:
        fig_surv = px.line(
            surv,
            x="day",
            y="retention_pct",
            color="entry_type",
            markers=True,
            color_discrete_map={"First Entry": PALETTE["secondary"], "Re-entry": PALETTE["primary"]},
            labels={"day": "Days Since Entry", "retention_pct": "Spells Still Charting (%)", "entry_type": "Entry Type"},
        )
        st.plotly_chart(style_plotly_fig(fig_surv, f"Comeback Survival Curve ({window}-Day Window)", 370), use_container_width=True)

    with c2:
        fig_decay = px.scatter(
            spells,
            x="rank_decay_speed",
            y="days_on_chart",
            color="entry_type",
            hover_data=["song", "artist", "sustainability_score"],
            color_discrete_map={"First Entry": PALETTE["secondary"], "Re-entry": PALETTE["accent"]},
            labels={"rank_decay_speed": "Rank Decay Speed (Positions / Day)", "days_on_chart": "Retention Days"},
        )
        st.plotly_chart(style_plotly_fig(fig_decay, "Rank Decay Speed vs. Chart Retention", 370), use_container_width=True)

    fig_vol = px.box(
        spells,
        x="entry_type",
        y="rank_volatility",
        color="entry_type",
        color_discrete_map={"First Entry": PALETTE["secondary"], "Re-entry": PALETTE["primary"]},
        labels={"entry_type": "", "rank_volatility": "Rank Volatility (Std Dev of Position)"},
    )
    st.plotly_chart(style_plotly_fig(fig_vol, "Rank Volatility Comparison", 330), use_container_width=True)


# ---------------------------------------------------------------------------
# 5. Content Attribute Analysis
# ---------------------------------------------------------------------------
def render_content_analysis(spells: pd.DataFrame, song_summary: pd.DataFrame) -> None:
    render_page_header("Content Attribute Analysis", "Assess how release format, explicitness, duration, and album size relate to performance.")
    if _empty_guard(song_summary, "songs"):
        return

    c1, c2 = st.columns(2)
    with c1:
        alb_counts = song_summary.groupby("album_type").agg(
            n=("track_id", "count"),
            avg_mom=("max_momentum_score", "mean"),
            avg_ret=("max_continuous_retention", "mean"),
        ).reset_index()
        alb_counts["label"] = alb_counts.apply(lambda r: f"{r['album_type'].title()} (n={int(r['n'])})", axis=1)
        fig_alb = px.bar(
            alb_counts,
            x="label",
            y="avg_mom",
            color="album_type",
            color_discrete_sequence=CHART_COLORS,
            labels={"label": "Album Type", "avg_mom": "Avg Max Momentum"},
        )
        st.plotly_chart(style_plotly_fig(fig_alb, "Single vs. Album Track Momentum", 350), use_container_width=True)

    with c2:
        exp_df = song_summary.copy()
        exp_df["content_rating"] = np.where(exp_df["is_explicit"], "Explicit", "Clean")
        exp_counts = exp_df["content_rating"].value_counts().to_dict()
        exp_df["rating_label"] = exp_df["content_rating"].map(lambda k: f"{k} (n={exp_counts.get(k, 0)})")
        fig_exp = px.box(
            exp_df,
            x="rating_label",
            y="max_momentum_score",
            color="content_rating",
            color_discrete_map={"Clean": PALETTE["secondary"], "Explicit": PALETTE["accent"]},
            labels={"rating_label": "Content Rating", "max_momentum_score": "Max Momentum Score"},
        )
        st.plotly_chart(style_plotly_fig(fig_exp, "Explicit vs. Clean Content Momentum", 350), use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        fig_dur = px.scatter(
            song_summary,
            x="duration_min",
            y="max_momentum_score",
            color="album_type",
            hover_data=["song", "artist"],
            color_discrete_sequence=CHART_COLORS,
            labels={"duration_min": "Duration (Minutes)", "max_momentum_score": "Max Momentum Score"},
        )
        st.plotly_chart(style_plotly_fig(fig_dur, "Song Duration vs. Momentum", 350), use_container_width=True)

    with c4:
        fig_size = px.scatter(
            song_summary,
            x="total_tracks",
            y="num_reentries",
            color="album_type",
            hover_data=["song", "artist"],
            color_discrete_sequence=CHART_COLORS,
            labels={"total_tracks": "Album Total Tracks", "num_reentries": "Re-entry Count"},
        )
        st.plotly_chart(style_plotly_fig(fig_size, "Album Size vs. Comeback Intensity", 350), use_container_width=True)

    c5, c6 = st.columns(2)
    with c5:
        size_b = compute_album_size_buckets(song_summary)
        if not size_b.empty:
            fig_sb = px.bar(
                size_b,
                x="size_bucket",
                y="avg_momentum",
                color="size_bucket",
                color_discrete_sequence=CHART_COLORS,
                labels={"size_bucket": "Release Size", "avg_momentum": "Avg Max Momentum"},
            )
            st.plotly_chart(style_plotly_fig(fig_sb, "Momentum by Release Size Bucket", 340), use_container_width=True)

    with c6:
        dur_b = compute_duration_buckets(song_summary)
        if not dur_b.empty:
            fig_db = px.bar(
                dur_b,
                x="duration_bucket",
                y="avg_momentum",
                color="duration_bucket",
                color_discrete_sequence=CHART_COLORS,
                labels={"duration_bucket": "Duration Bucket", "avg_momentum": "Avg Max Momentum"},
            )
            st.plotly_chart(style_plotly_fig(fig_db, "Momentum by Song Duration Bucket", 340), use_container_width=True)


# ---------------------------------------------------------------------------
# 6. Fandom Intensity Leaderboard
# ---------------------------------------------------------------------------
def render_fandom_leaderboard(song_summary: pd.DataFrame, artist_df: pd.DataFrame) -> None:
    render_page_header("Fandom Intensity Intelligence", "Behavioral proxy rankings inferred from re-entry frequency, momentum, and recovery speed.")
    st.markdown(
        '<div class="disclaimer-box">Methodology Note: Fandom Intensity Proxy (F = 0.35E + 0.30M + 0.20G + 0.15V) '
        "is inferred strictly from South Korea Top 50 playlist behavior. It does not directly measure fan counts "
        "or prove causality.</div>",
        unsafe_allow_html=True,
    )
    if _empty_guard(song_summary, "songs"):
        return

    top_n = st.radio("Leaderboard Size", [10, 20], horizontal=True)
    top_songs = song_summary.sort_values("fandom_score", ascending=False).head(top_n)

    c1, c2 = st.columns([1.2, 1])
    with c1:
        st.markdown(f'<div class="section-header">Top {top_n} Songs by Fandom Intensity Proxy</div>', unsafe_allow_html=True)
        disp = top_songs[["album_cover_url", "song", "artist", "fandom_score", "num_reentries", "max_momentum_score", "norm_G"]].copy()
        disp = disp.rename(columns={"norm_G": "recovery_speed"})
        st.dataframe(
            disp,
            column_config={
                "album_cover_url": st.column_config.ImageColumn("Cover", width="small"),
                "fandom_score": st.column_config.ProgressColumn("Fandom Score", min_value=0, max_value=100, format="%.1f"),
            },
            hide_index=True,
            use_container_width=True,
        )

    with c2:
        st.markdown('<div class="section-header">Top Artists by Avg Fandom Proxy</div>', unsafe_allow_html=True)
        top_art = artist_df.head(top_n)
        fig_art = px.bar(
            top_art.sort_values("avg_fandom_score"),
            x="avg_fandom_score",
            y="artist",
            orientation="h",
            color="total_reentries",
            color_continuous_scale=["#22D3EE", "#A78BFA", "#F472B6"],
            labels={"avg_fandom_score": "Avg Fandom Proxy", "artist": "", "total_reentries": "Re-entries"},
        )
        st.plotly_chart(style_plotly_fig(fig_art, f"Top {top_n} Artists", 420), use_container_width=True)

    cons_df = compute_artist_momentum_consistency(song_summary.rename(columns={"max_momentum_score": "momentum_score", "total_spells": "spell_num"}))
    if not cons_df.empty:
        fig_cons = px.scatter(
            cons_df,
            x="avg_momentum",
            y="momentum_std",
            size="spells",
            hover_name="artist",
            color_discrete_sequence=[PALETTE["primary"]],
            labels={"avg_momentum": "Avg Momentum", "momentum_std": "Momentum Std Dev"},
        )
        st.plotly_chart(style_plotly_fig(fig_cons, "Artist Momentum Consistency (Avg vs. Volatility)", CHART_HEIGHT_GRID), use_container_width=True)


# ---------------------------------------------------------------------------
# 7. Statistical Insights
# ---------------------------------------------------------------------------
def render_statistical_insights(spells: pd.DataFrame, song_summary: pd.DataFrame) -> None:
    render_page_header("Statistical Insights", "Hypothesis tests, Spearman/Pearson correlations, and IQR outlier detection.")
    if _empty_guard(spells, "chart spells"):
        return

    st.markdown('<div class="section-header">Correlation Analysis (Pearson & Spearman)</div>', unsafe_allow_html=True)
    corr_df = compute_correlations(
        song_summary,
        [
            ("duration_min", "max_momentum_score"),
            ("total_tracks", "num_reentries"),
            ("num_reentries", "max_momentum_score"),
            ("avg_sustainability", "fandom_score"),
            ("total_appearances", "best_rank"),
        ],
    )
    st.dataframe(corr_df, hide_index=True, use_container_width=True)

    corr_mat = compute_correlation_matrix(song_summary)
    if not corr_mat.empty:
        fig_hm = px.imshow(
            corr_mat,
            text_auto=True,
            color_continuous_scale=["#22D3EE", "#181824", "#A78BFA"],
            zmin=-1,
            zmax=1,
        )
        st.plotly_chart(style_plotly_fig(fig_hm, "Spearman Correlation Heatmap", 400), use_container_width=True)

    st.markdown('<div class="section-header">Group Significance Tests (Mann-Whitney U & Welch t-test)</div>', unsafe_allow_html=True)
    tests = [
        run_group_comparison(
            spells[spells["is_reentry"]]["momentum_score"],
            spells[~spells["is_reentry"]]["momentum_score"],
            "Re-entry",
            "First Entry",
            "Momentum Score",
        ),
        run_group_comparison(
            song_summary[song_summary["album_type"] == "single"]["max_momentum_score"],
            song_summary[song_summary["album_type"] == "album"]["max_momentum_score"],
            "Single",
            "Album",
            "Max Momentum Score",
        ),
        run_group_comparison(
            song_summary[song_summary["is_explicit"]]["max_momentum_score"],
            song_summary[~song_summary["is_explicit"]]["max_momentum_score"],
            "Explicit",
            "Clean",
            "Max Momentum Score",
        ),
    ]
    st.dataframe(pd.DataFrame(tests), hide_index=True, use_container_width=True)

    st.markdown('<div class="section-header">Outlier Detection (IQR Method on Fandom Score)</div>', unsafe_allow_html=True)
    outliers = detect_iqr_outliers(song_summary, "fandom_score")
    if not outliers.empty:
        st.dataframe(
            outliers[["song", "artist", "fandom_score", "num_reentries", "max_momentum_score"]].head(15),
            hide_index=True,
            use_container_width=True,
        )
    else:
        st.info("No upper IQR outliers detected for Fandom Score in the current selection.")


# ---------------------------------------------------------------------------
# 8. Research Reports & Export
# ---------------------------------------------------------------------------
def render_research_reports(
    df: pd.DataFrame,
    spells: pd.DataFrame,
    song_summary: pd.DataFrame,
    artist_df: pd.DataFrame,
    quality_report: DataQualityReport,
) -> None:
    render_page_header("Research Reports & Export", "Automated findings, data quality audit, and downloadable research datasets.")
    if _empty_guard(df):
        return

    summary = generate_research_summary(spells, song_summary, artist_df)
    st.markdown('<div class="section-header">Automated Key Findings</div>', unsafe_allow_html=True)
    for f in summary["findings"]:
        st.markdown(f'<div class="insight-box">{f}</div>', unsafe_allow_html=True)

    st.markdown('<div class="section-header">Data-Driven Recommendations</div>', unsafe_allow_html=True)
    for r in summary["recommendations"]:
        st.markdown(f'<div class="insight-box">{r}</div>', unsafe_allow_html=True)

    st.markdown('<div class="section-header">Data Quality & Cleaning Report</div>', unsafe_allow_html=True)
    q_cols = st.columns(4)
    with q_cols[0]:
        render_kpi_card("Raw Rows", f"{quality_report.raw_rows:,}")
    with q_cols[1]:
        render_kpi_card("Clean Rows", f"{quality_report.clean_rows:,}")
    with q_cols[2]:
        render_kpi_card("Observed Days", f"{quality_report.observed_days} / {quality_report.expected_days}", f"{quality_report.snapshot_completeness_pct:.1f}% complete")
    with q_cols[3]:
        render_kpi_card("Missing Snapshots", f"{len(quality_report.missing_snapshot_dates)}")

    if quality_report.cleaning_notes:
        for note in quality_report.cleaning_notes:
            st.caption(f"• {note}")

    st.markdown('<div class="section-header">Export Research Datasets</div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    with c1:
        st.download_button(
            "Download Song Summary (CSV)",
            data=song_summary.to_csv(index=False).encode("utf-8"),
            file_name="k_momentum_song_summary.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with c2:
        excel_buf = io.BytesIO()
        with pd.ExcelWriter(excel_buf, engine="openpyxl") as writer:
            song_summary.to_excel(writer, sheet_name="Song_Summary", index=False)
            spells.to_excel(writer, sheet_name="Chart_Spells", index=False)
            artist_df.to_excel(writer, sheet_name="Artist_Leaderboard", index=False)
        st.download_button(
            "Download Full Workbook (Excel)",
            data=excel_buf.getvalue(),
            file_name="k_momentum_intelligence.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )
    with c3:
        md_lines = ["# K-Momentum Intelligence Research Summary\n", "## Key Findings\n"]
        md_lines.extend([f"- {x}\n" for x in summary["findings"]])
        md_lines.append("\n## Recommendations\n")
        md_lines.extend([f"- {x}\n" for x in summary["recommendations"]])
        st.download_button(
            "Download Research Summary (MD)",
            data="".join(md_lines).encode("utf-8"),
            file_name="k_momentum_research_summary.md",
            mime="text/markdown",
            use_container_width=True,
        )

    c4, c5 = st.columns(2)
    with c4:
        st.download_button(
            "Download Chart Spells (CSV)",
            data=spells.to_csv(index=False).encode("utf-8"),
            file_name="k_momentum_chart_spells.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with c5:
        st.download_button(
            "Download Artist Leaderboard (CSV)",
            data=artist_df.to_csv(index=False).encode("utf-8"),
            file_name="k_momentum_artist_leaderboard.csv",
            mime="text/csv",
            use_container_width=True,
        )

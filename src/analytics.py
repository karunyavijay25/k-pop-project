"""Core analytical engine for K-Momentum Intelligence."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from scipy import stats


def minmax_0_100(series: pd.Series) -> pd.Series:
    """Normalize a numeric series to [0, 100], handling constant/empty series."""
    if series.empty:
        return series.astype(float)
    s = series.astype(float)
    min_v = s.min()
    max_v = s.max()
    if pd.isna(min_v) or pd.isna(max_v) or max_v == min_v:
        return pd.Series(50.0, index=s.index) if s.notna().any() else pd.Series(0.0, index=s.index)
    return ((s - min_v) / (max_v - min_v) * 100.0).fillna(0.0)


def compute_chart_spells(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Detect chart stints (first entries and re-entries) and compute momentum & sustainability.

    A re-entry occurs when a song returns after at least one complete *observed* day
    of absence. Missing snapshot dates are excluded from the observed-date index so
    they never trigger false exits.
    """
    if df.empty:
        return pd.DataFrame(), pd.DataFrame()

    observed_dates = np.sort(df["date"].unique())
    date_to_obs_idx = {d: i for i, d in enumerate(observed_dates)}

    work = df.sort_values(["track_id", "date"]).copy()
    work["obs_idx"] = work["date"].map(date_to_obs_idx)
    work["prev_obs_idx"] = work.groupby("track_id")["obs_idx"].shift(1)
    work["is_new_spell"] = work["prev_obs_idx"].isna() | ((work["obs_idx"] - work["prev_obs_idx"]) > 1)
    work["spell_num"] = work.groupby("track_id")["is_new_spell"].cumsum()

    # Aggregate each spell
    grouped = work.groupby(["track_id", "spell_num"], sort=False)

    spells = grouped.agg(
        song=("song", "first"),
        artist=("artist", "first"),
        album_type=("album_type", "first"),
        total_tracks=("total_tracks", "first"),
        is_explicit=("is_explicit", "first"),
        duration_min=("duration_min", "first"),
        album_cover_url=("album_cover_url", "first"),
        entry_date=("date", "min"),
        exit_date=("date", "max"),
        entry_obs_idx=("obs_idx", "min"),
        exit_obs_idx=("obs_idx", "max"),
        days_on_chart=("date", "count"),
        entry_rank=("position", "first"),
        last_rank=("position", "last"),
        peak_rank=("position", "min"),
        avg_rank=("position", "mean"),
        rank_volatility=("position", "std"),
        entry_popularity=("popularity", "first"),
        peak_popularity=("popularity", "max"),
        last_popularity=("popularity", "last"),
    ).reset_index()

    spells["rank_volatility"] = spells["rank_volatility"].fillna(0.0)
    spells["is_reentry"] = spells["spell_num"] > 1
    spells["entry_type"] = np.where(spells["is_reentry"], "Re-entry", "First Entry")
    max_obs_idx = int(observed_dates.shape[0] - 1)
    spells["is_right_censored"] = spells["exit_obs_idx"] == max_obs_idx

    # Peak date & days to peak within each spell
    peak_rows = (
        work.sort_values(["track_id", "spell_num", "position", "date"])
        .drop_duplicates(subset=["track_id", "spell_num"], keep="first")
        [["track_id", "spell_num", "date"]]
        .rename(columns={"date": "peak_date"})
    )
    spells = spells.merge(peak_rows, on=["track_id", "spell_num"], how="left")
    spells["days_to_peak"] = (spells["peak_date"] - spells["entry_date"]).dt.days.clip(lower=0)

    # 7-day rank movement: rank at ~7th day (or last day in first 7 days) minus entry_rank
    work["days_since_entry"] = (
        work["date"] - work.groupby(["track_id", "spell_num"])["date"].transform("min")
    ).dt.days
    within_7d = work[work["days_since_entry"] <= 7]
    day7_rows = (
        within_7d.sort_values(["track_id", "spell_num", "days_since_entry"])
        .drop_duplicates(subset=["track_id", "spell_num"], keep="last")
        [["track_id", "spell_num", "position"]]
        .rename(columns={"position": "rank_day_7"})
    )
    spells = spells.merge(day7_rows, on=["track_id", "spell_num"], how="left")
    spells["rank_movement_7d"] = spells["entry_rank"] - spells["rank_day_7"]  # positive = climbed

    # Previous spell context for re-entries
    spells = spells.sort_values(["track_id", "spell_num"]).reset_index(drop=True)
    spells["prev_exit_date"] = spells.groupby("track_id")["exit_date"].shift(1)
    spells["prev_exit_obs_idx"] = spells.groupby("track_id")["exit_obs_idx"].shift(1)
    spells["prev_exit_rank"] = spells.groupby("track_id")["last_rank"].shift(1)
    spells["prev_exit_popularity"] = spells.groupby("track_id")["last_popularity"].shift(1)

    spells["days_absent_before"] = (spells["entry_date"] - spells["prev_exit_date"]).dt.days
    spells["observed_days_absent"] = spells["entry_obs_idx"] - spells["prev_exit_obs_idx"] - 1

    # Momentum components
    # Rank improvement: for re-entries, improvement from entry_rank (or prev_exit_rank) to peak_rank
    spells["rank_improvement"] = np.clip(
        np.where(
            spells["is_reentry"],
            np.maximum(spells["entry_rank"] - spells["peak_rank"], spells["prev_exit_rank"].fillna(spells["entry_rank"]) - spells["peak_rank"]),
            spells["entry_rank"] - spells["peak_rank"],
        ),
        0,
        None,
    )

    baseline_pop = np.where(
        spells["is_reentry"] & spells["prev_exit_popularity"].notna(),
        spells["prev_exit_popularity"],
        spells["entry_popularity"],
    )
    spells["popularity_change"] = (spells["peak_popularity"] - baseline_pop).fillna(0.0)
    spells["popularity_growth_pct"] = np.where(
        pd.Series(baseline_pop) > 0,
        (spells["popularity_change"] / pd.Series(baseline_pop)) * 100.0,
        0.0,
    )

    spells["short_term_retention"] = spells["days_on_chart"].clip(upper=14)

    spells["norm_R"] = minmax_0_100(spells["rank_improvement"])
    spells["norm_P"] = minmax_0_100(spells["popularity_change"].clip(lower=0))
    spells["norm_S"] = minmax_0_100(spells["short_term_retention"])
    spells["momentum_score"] = (
        0.40 * spells["norm_R"] + 0.30 * spells["norm_P"] + 0.30 * spells["norm_S"]
    ).round(2)

    # Sustainability metrics
    spells["peak_to_decay_movement"] = (spells["last_rank"] - spells["peak_rank"]).clip(lower=0)
    decay_days = (spells["exit_date"] - spells["peak_date"]).dt.days.clip(lower=1)
    spells["rank_decay_speed"] = (spells["peak_to_decay_movement"] / decay_days).round(3)

    norm_ret = minmax_0_100(spells["days_on_chart"])
    norm_inv_decay = 100.0 - minmax_0_100(spells["rank_decay_speed"])
    norm_inv_vol = 100.0 - minmax_0_100(spells["rank_volatility"])
    spells["sustainability_score"] = (
        0.50 * norm_ret + 0.30 * norm_inv_decay + 0.20 * norm_inv_vol
    ).round(2)

    # Song-level summary
    reentry_only = spells[spells["is_reentry"]]
    reentry_agg = reentry_only.groupby("track_id").agg(
        avg_gap_days=("days_absent_before", "mean"),
        max_reentry_momentum=("momentum_score", "max"),
    )

    song_summary = (
        spells.groupby("track_id")
        .agg(
            song=("song", "first"),
            artist=("artist", "first"),
            album_type=("album_type", "first"),
            total_tracks=("total_tracks", "first"),
            is_explicit=("is_explicit", "first"),
            duration_min=("duration_min", "first"),
            album_cover_url=("album_cover_url", "first"),
            first_entry_date=("entry_date", "min"),
            last_exit_date=("exit_date", "max"),
            total_appearances=("days_on_chart", "sum"),
            total_spells=("spell_num", "max"),
            max_continuous_retention=("days_on_chart", "max"),
            best_rank=("peak_rank", "min"),
            avg_rank=("avg_rank", "mean"),
            avg_momentum_score=("momentum_score", "mean"),
            max_momentum_score=("momentum_score", "max"),
            avg_sustainability=("sustainability_score", "mean"),
            avg_days_to_peak=("days_to_peak", "mean"),
            max_pop_spike=("popularity_change", "max"),
        )
        .reset_index()
    )
    song_summary["num_reentries"] = (song_summary["total_spells"] - 1).clip(lower=0)
    song_summary = song_summary.merge(reentry_agg, on="track_id", how="left")
    song_summary["avg_gap_days"] = song_summary["avg_gap_days"].fillna(0.0).round(1)
    song_summary["max_reentry_momentum"] = song_summary["max_reentry_momentum"].fillna(0.0).round(2)

    # Fandom Intensity Proxy: F = 0.35E + 0.30M + 0.20G + 0.15V
    recovery_speed_raw = 1.0 / (song_summary["avg_days_to_peak"] + 1.0)
    spike_sharpness_raw = song_summary["max_pop_spike"].clip(lower=0) / (song_summary["avg_days_to_peak"] + 1.0)

    song_summary["norm_E"] = minmax_0_100(song_summary["num_reentries"])
    song_summary["norm_M"] = minmax_0_100(song_summary["max_momentum_score"])
    song_summary["norm_G"] = minmax_0_100(recovery_speed_raw)
    song_summary["norm_V"] = minmax_0_100(spike_sharpness_raw)
    song_summary["fandom_score"] = (
        0.35 * song_summary["norm_E"]
        + 0.30 * song_summary["norm_M"]
        + 0.20 * song_summary["norm_G"]
        + 0.15 * song_summary["norm_V"]
    ).round(2)

    return spells, song_summary


def compute_artist_leaderboard(song_summary: pd.DataFrame) -> pd.DataFrame:
    """Aggregate song-level metrics to artist-level comeback & fandom performance."""
    if song_summary.empty:
        return pd.DataFrame()
    artist_df = (
        song_summary.groupby("artist")
        .agg(
            songs_charted=("track_id", "count"),
            total_appearances=("total_appearances", "sum"),
            total_reentries=("num_reentries", "sum"),
            avg_fandom_score=("fandom_score", "mean"),
            max_fandom_score=("fandom_score", "max"),
            avg_momentum_score=("avg_momentum_score", "mean"),
            best_rank=("best_rank", "min"),
        )
        .reset_index()
        .sort_values(["avg_fandom_score", "total_reentries"], ascending=[False, False])
        .reset_index(drop=True)
    )
    return artist_df.round(2)


def compute_monthly_comeback_trends(spells: pd.DataFrame) -> pd.DataFrame:
    """Aggregate monthly counts of First Entry vs Re-entry spells."""
    if spells.empty:
        return pd.DataFrame(columns=["month", "entry_type", "spell_count", "avg_momentum"])
    work = spells.copy()
    work["month"] = work["entry_date"].dt.to_period("M").astype(str)
    return (
        work.groupby(["month", "entry_type"], as_index=False)
        .agg(spell_count=("spell_num", "count"), avg_momentum=("momentum_score", "mean"))
        .round(2)
    )


def compute_reentry_tier(song_summary: pd.DataFrame) -> pd.DataFrame:
    """Categorize songs into re-entry frequency tiers."""
    if song_summary.empty:
        return pd.DataFrame(columns=["tier", "song_count"])
    bins = [-1, 0, 1, 3, 10**6]
    labels = ["Single-Run (0)", "1x Comeback", "2-3x Comeback", "4+x Perennial"]
    tiers = pd.cut(song_summary["num_reentries"], bins=bins, labels=labels)
    out = tiers.value_counts().reindex(labels, fill_value=0).reset_index()
    out.columns = ["tier", "song_count"]
    return out


def compute_album_size_buckets(song_summary: pd.DataFrame) -> pd.DataFrame:
    """Group songs by release size (Single 1, EP 2-6, Album 7+)."""
    if song_summary.empty:
        return pd.DataFrame(columns=["size_bucket", "song_count", "avg_momentum", "avg_reentries"])
    work = song_summary.dropna(subset=["total_tracks"]).copy()
    work["size_bucket"] = pd.cut(
        work["total_tracks"],
        bins=[0, 1, 6, 10**6],
        labels=["Single (1)", "EP / Mini (2-6)", "Full Album (7+)"],
    )
    return (
        work.groupby("size_bucket", observed=False, as_index=False)
        .agg(
            song_count=("track_id", "count"),
            avg_momentum=("max_momentum_score", "mean"),
            avg_reentries=("num_reentries", "mean"),
        )
        .round(2)
    )


def compute_duration_buckets(song_summary: pd.DataFrame) -> pd.DataFrame:
    """Group songs by track duration (<2.5m, 2.5-3.5m, >3.5m)."""
    if song_summary.empty:
        return pd.DataFrame(columns=["duration_bucket", "song_count", "avg_momentum"])
    work = song_summary.dropna(subset=["duration_min"]).copy()
    work["duration_bucket"] = pd.cut(
        work["duration_min"],
        bins=[0, 2.5, 3.5, 10**6],
        labels=["Short (<2.5m)", "Standard (2.5-3.5m)", "Long (>3.5m)"],
    )
    return (
        work.groupby("duration_bucket", observed=False, as_index=False)
        .agg(song_count=("track_id", "count"), avg_momentum=("max_momentum_score", "mean"))
        .round(2)
    )


def compute_first_entry_vs_reentry_summary(spells: pd.DataFrame) -> pd.DataFrame:
    """Return a clean summary table comparing First Entry vs Re-entry spells."""
    if spells.empty:
        return pd.DataFrame()
    return (
        spells.groupby("entry_type", as_index=False)
        .agg(
            spells=("spell_num", "count"),
            avg_momentum=("momentum_score", "mean"),
            median_peak_rank=("peak_rank", "median"),
            avg_retention_days=("days_on_chart", "mean"),
            top10_rate_pct=("peak_rank", lambda s: (s <= 10).mean() * 100.0),
        )
        .round(2)
    )


def compute_top10_retention_rate(spells: pd.DataFrame) -> float:
    """Return percentage of spells that peak inside the Top 10."""
    if spells.empty:
        return 0.0
    return round(float((spells["peak_rank"] <= 10).mean() * 100.0), 1)


def compute_artist_momentum_consistency(spells: pd.DataFrame) -> pd.DataFrame:
    """Compute artist-level average momentum vs momentum standard deviation."""
    if spells.empty:
        return pd.DataFrame()
    agg = (
        spells.groupby("artist", as_index=False)
        .agg(
            spells=("spell_num", "count"),
            avg_momentum=("momentum_score", "mean"),
            momentum_std=("momentum_score", "std"),
        )
        .fillna({"momentum_std": 0.0})
    )
    return agg[agg["spells"] >= 2].round(2)


def compute_rank_velocity(df: pd.DataFrame) -> pd.DataFrame:
    """Compute day-over-day rank change per track (positive = climbed up)."""
    if df.empty:
        return pd.DataFrame()
    work = df.sort_values(["track_id", "date"]).copy()
    work["rank_velocity"] = work.groupby("track_id")["position"].shift(1) - work["position"]
    return work


def compute_survival_curve(spells: pd.DataFrame, max_window: int = 30) -> pd.DataFrame:
    """Compute survival-style retention curve (% of spells still charting at day k)."""
    if spells.empty:
        return pd.DataFrame(columns=["day", "entry_type", "retention_pct", "remaining_spells"])

    rows: list[dict[str, Any]] = []
    for entry_type, grp in spells.groupby("entry_type"):
        total = len(grp)
        if total == 0:
            continue
        durations = grp["days_on_chart"].values
        for day in range(1, max_window + 1):
            remaining = int((durations >= day).sum())
            rows.append(
                {
                    "day": day,
                    "entry_type": entry_type,
                    "retention_pct": round(remaining / total * 100.0, 2),
                    "remaining_spells": remaining,
                }
            )
    return pd.DataFrame(rows)


def compute_cohens_d(a: pd.Series, b: pd.Series) -> float:
    """Compute Cohen's d effect size between two numeric samples."""
    if len(a) < 2 or len(b) < 2:
        return np.nan
    s1, s2 = a.std(ddof=1), b.std(ddof=1)
    pooled = np.sqrt(((len(a) - 1) * s1**2 + (len(b) - 1) * s2**2) / (len(a) + len(b) - 2))
    if pooled == 0 or pd.isna(pooled):
        return 0.0
    return round(float((a.mean() - b.mean()) / pooled), 3)


def run_group_comparison(
    group_a: pd.Series,
    group_b: pd.Series,
    label_a: str,
    label_b: str,
    metric_name: str,
) -> dict[str, Any]:
    """Run Mann-Whitney U and Welch's t-test with sample sizes."""
    a = group_a.dropna()
    b = group_b.dropna()
    res: dict[str, Any] = {
        "metric": metric_name,
        "group_a": label_a,
        "n_a": len(a),
        "mean_a": round(float(a.mean()), 3) if len(a) else np.nan,
        "median_a": round(float(a.median()), 3) if len(a) else np.nan,
        "group_b": label_b,
        "n_b": len(b),
        "mean_b": round(float(b.mean()), 3) if len(b) else np.nan,
        "median_b": round(float(b.median()), 3) if len(b) else np.nan,
        "mwu_p_value": np.nan,
        "welch_p_value": np.nan,
        "cohens_d": np.nan,
        "significant_05": False,
    }
    if len(a) >= 3 and len(b) >= 3:
        _, mwu_p = stats.mannwhitneyu(a, b, alternative="two-sided")
        _, t_p = stats.ttest_ind(a, b, equal_var=False)
        res["mwu_p_value"] = round(float(mwu_p), 5)
        res["welch_p_value"] = round(float(t_p), 5)
        res["cohens_d"] = compute_cohens_d(a, b)
        res["significant_05"] = bool(mwu_p < 0.05)
    return res


def compute_correlations(df: pd.DataFrame, pairs: list[tuple[str, str]]) -> pd.DataFrame:
    """Compute Pearson and Spearman correlations with p-values and sample sizes."""
    rows = []
    for col_x, col_y in pairs:
        sub = df[[col_x, col_y]].dropna()
        n = len(sub)
        if n >= 3 and sub[col_x].nunique() > 1 and sub[col_y].nunique() > 1:
            pr, pp = stats.pearsonr(sub[col_x], sub[col_y])
            sr, sp = stats.spearmanr(sub[col_x], sub[col_y])
            rows.append(
                {
                    "variable_x": col_x,
                    "variable_y": col_y,
                    "n": n,
                    "pearson_r": round(float(pr), 4),
                    "pearson_p": round(float(pp), 5),
                    "spearman_rho": round(float(sr), 4),
                    "spearman_p": round(float(sp), 5),
                    "significant_05": bool(sp < 0.05),
                }
            )
        else:
            rows.append(
                {
                    "variable_x": col_x,
                    "variable_y": col_y,
                    "n": n,
                    "pearson_r": np.nan,
                    "pearson_p": np.nan,
                    "spearman_rho": np.nan,
                    "spearman_p": np.nan,
                    "significant_05": False,
                }
            )
    return pd.DataFrame(rows)


def compute_correlation_matrix(song_summary: pd.DataFrame) -> pd.DataFrame:
    """Compute Spearman correlation matrix for key numeric song-level metrics."""
    cols = [
        "num_reentries",
        "max_momentum_score",
        "avg_sustainability",
        "fandom_score",
        "best_rank",
        "total_appearances",
        "duration_min",
    ]
    available = [c for c in cols if c in song_summary.columns]
    if len(available) < 2 or song_summary.empty:
        return pd.DataFrame()
    return song_summary[available].corr(method="spearman").round(3)


def detect_iqr_outliers(df: pd.DataFrame, col: str) -> pd.DataFrame:
    """Return rows exceeding Q3 + 1.5 * IQR for a given numeric column."""
    if df.empty or col not in df.columns:
        return pd.DataFrame()
    s = df[col].dropna()
    if len(s) < 4:
        return pd.DataFrame()
    q1 = s.quantile(0.25)
    q3 = s.quantile(0.75)
    iqr = q3 - q1
    upper = q3 + 1.5 * iqr
    return df[df[col] > upper].sort_values(col, ascending=False)


def generate_research_summary(
    spells: pd.DataFrame,
    song_summary: pd.DataFrame,
    artist_df: pd.DataFrame,
) -> dict[str, Any]:
    """Generate data-driven findings and recommendations from actual computed metrics."""
    if spells.empty or song_summary.empty:
        return {"findings": ["No data matches the current filter selection."], "recommendations": []}

    reentries = spells[spells["is_reentry"]]
    first_entries = spells[~spells["is_reentry"]]

    top_reentry_song = song_summary.sort_values("num_reentries", ascending=False).iloc[0]
    top_fandom_song = song_summary.sort_values("fandom_score", ascending=False).iloc[0]
    top_artist = artist_df.iloc[0] if not artist_df.empty else None

    findings = [
        f"Analyzed {len(song_summary):,} unique songs across {song_summary['artist'].nunique():,} artists "
        f"({len(reentries):,} total re-entry events vs {len(first_entries):,} initial chart entries).",
        f"Most re-entered track: '{top_reentry_song['song']}' by {top_reentry_song['artist']} "
        f"with {int(top_reentry_song['num_reentries'])} chart re-entries and {int(top_reentry_song['total_appearances'])} total appearances.",
        f"Average comeback momentum score is {reentries['momentum_score'].mean():.1f}/100 "
        f"compared to {first_entries['momentum_score'].mean():.1f}/100 for first entries."
        if not reentries.empty
        else f"Average first-entry momentum score is {first_entries['momentum_score'].mean():.1f}/100 (no re-entries in current filter).",
        f"Highest Fandom Intensity Proxy: '{top_fandom_song['song']}' by {top_fandom_song['artist']} "
        f"(Score: {top_fandom_song['fandom_score']:.1f}/100).",
    ]
    if top_artist is not None:
        findings.append(
            f"Top comeback artist by average Fandom Intensity Proxy: {top_artist['artist']} "
            f"(Avg Score: {top_artist['avg_fandom_score']:.1f}, Total Re-entries: {int(top_artist['total_reentries'])})."
        )

    recommendations = [
        "Time promotional pushes around the 7-day post-re-entry window to convert short-term comeback spikes into sustained chart retention.",
        "Monitor songs with high re-entry frequency but short retention (<7 days) as prime candidates for targeted playlisting or remix releases.",
        "Use Fandom Intensity Proxy scores as directional behavioral signals alongside streaming & social metrics, noting that playlist behavior does not directly measure fan counts or prove causality.",
    ]
    return {"findings": findings, "recommendations": recommendations}

"""Data loading, validation, normalization, and quality reporting."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, BinaryIO

import numpy as np
import pandas as pd

REQUIRED_COLUMNS = [
    "date",
    "position",
    "song",
    "artist",
    "popularity",
    "duration_ms",
    "album_type",
    "total_tracks",
    "is_explicit",
    "album_cover_url",
]


@dataclass
class DataQualityReport:
    raw_rows: int = 0
    clean_rows: int = 0
    missing_columns: list[str] = field(default_factory=list)
    missing_values_by_col: dict[str, int] = field(default_factory=dict)
    exact_duplicates_removed: int = 0
    chart_slot_duplicates_removed: int = 0
    unparsed_dates_removed: int = 0
    invalid_popularity_count: int = 0
    invalid_position_count: int = 0
    invalid_duration_count: int = 0
    invalid_total_tracks_count: int = 0
    date_min: pd.Timestamp | None = None
    date_max: pd.Timestamp | None = None
    expected_days: int = 0
    observed_days: int = 0
    missing_snapshot_dates: list[str] = field(default_factory=list)
    incomplete_snapshot_dates: dict[str, int] = field(default_factory=dict)
    cleaning_notes: list[str] = field(default_factory=list)

    @property
    def snapshot_completeness_pct(self) -> float:
        if self.expected_days <= 0:
            return 0.0
        return round((self.observed_days / self.expected_days) * 100.0, 2)


def _normalize_str(series: pd.Series) -> pd.Series:
    return (
        series.fillna("")
        .astype(str)
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
        .str.lower()
    )


def _parse_dates(series: pd.Series) -> pd.Series:
    parsed = pd.to_datetime(series, format="%d-%m-%Y", errors="coerce")
    if parsed.isna().mean() > 0.5:
        parsed_iso = pd.to_datetime(series, format="%Y-%m-%d", errors="coerce")
        if parsed_iso.isna().sum() < parsed.isna().sum():
            parsed = parsed_iso
    if parsed.isna().any():
        fallback = pd.to_datetime(series[parsed.isna()], errors="coerce")
        parsed.loc[parsed.isna()] = fallback
    return parsed


def _parse_bool(series: pd.Series) -> pd.Series:
    if pd.api.types.is_bool_dtype(series):
        return series.fillna(False)
    return (
        series.astype(str)
        .str.strip()
        .str.lower()
        .isin({"true", "1", "yes", "t", "y"})
    )


def load_and_clean_data(source: str | BinaryIO) -> tuple[pd.DataFrame, DataQualityReport]:
    """Load CSV, validate schema, clean anomalies, and return clean DataFrame + report."""
    raw_df = pd.read_csv(source)
    report = DataQualityReport(raw_rows=len(raw_df))

    missing_cols = [c for c in REQUIRED_COLUMNS if c not in raw_df.columns]
    if missing_cols:
        report.missing_columns = missing_cols
        raise ValueError(f"Missing required columns: {', '.join(missing_cols)}")

    df = raw_df.copy()
    report.missing_values_by_col = {
        col: int(df[col].isna().sum()) for col in REQUIRED_COLUMNS if df[col].isna().any()
    }

    # 1. Exact duplicate removal
    exact_dups = int(df.duplicated().sum())
    if exact_dups > 0:
        df = df.drop_duplicates().reset_index(drop=True)
        report.exact_duplicates_removed = exact_dups
        report.cleaning_notes.append(
            f"Removed {exact_dups} exact duplicate rows (all columns identical)."
        )

    # 2. Date parsing
    df["date"] = _parse_dates(df["date"])
    unparsed = int(df["date"].isna().sum())
    if unparsed > 0:
        df = df.dropna(subset=["date"]).reset_index(drop=True)
        report.unparsed_dates_removed = unparsed
        report.cleaning_notes.append(
            f"Removed {unparsed} rows with unparseable date values."
        )

    # 3. Numeric coercion & validation
    df["position"] = pd.to_numeric(df["position"], errors="coerce")
    df["popularity"] = pd.to_numeric(df["popularity"], errors="coerce")
    df["duration_ms"] = pd.to_numeric(df["duration_ms"], errors="coerce")
    df["total_tracks"] = pd.to_numeric(df["total_tracks"], errors="coerce")

    invalid_pos = int((df["position"].isna() | (df["position"] < 1) | (df["position"] > 50)).sum())
    if invalid_pos > 0:
        report.invalid_position_count = invalid_pos
        df = df[(df["position"] >= 1) & (df["position"] <= 50)].copy()
        report.cleaning_notes.append(
            f"Removed {invalid_pos} rows with invalid chart positions outside 1-50."
        )
    df["position"] = df["position"].astype(int)

    invalid_pop = int((df["popularity"].isna() | (df["popularity"] < 0) | (df["popularity"] > 100)).sum())
    if invalid_pop > 0:
        report.invalid_popularity_count = invalid_pop
        df.loc[(df["popularity"] < 0) | (df["popularity"] > 100), "popularity"] = np.nan
        report.cleaning_notes.append(
            f"Flagged {invalid_pop} out-of-range or missing popularity values as NaN (retained rows)."
        )

    invalid_dur = int((df["duration_ms"].isna() | (df["duration_ms"] <= 0)).sum())
    if invalid_dur > 0:
        report.invalid_duration_count = invalid_dur
        df.loc[df["duration_ms"] <= 0, "duration_ms"] = np.nan
        report.cleaning_notes.append(
            f"Flagged {invalid_dur} missing or non-positive duration_ms values as NaN."
        )

    invalid_tracks = int((df["total_tracks"].isna() | (df["total_tracks"] < 1)).sum())
    if invalid_tracks > 0:
        report.invalid_total_tracks_count = invalid_tracks
        df.loc[df["total_tracks"] < 1, "total_tracks"] = np.nan
        report.cleaning_notes.append(
            f"Flagged {invalid_tracks} missing or invalid total_tracks (<1) values as NaN."
        )

    # 4. Normalization
    df["song"] = df["song"].fillna("Unknown Song").astype(str).str.strip()
    df["artist"] = df["artist"].fillna("Unknown Artist").astype(str).str.strip()
    df["song_norm"] = _normalize_str(df["song"])
    df["artist_norm"] = _normalize_str(df["artist"])
    df["track_id"] = df["song_norm"] + " || " + df["artist_norm"]
    df["duration_min"] = (df["duration_ms"] / 60000.0).round(3)
    df["album_type"] = (
        df["album_type"].fillna("unknown").astype(str).str.strip().str.lower()
    )
    df["is_explicit"] = _parse_bool(df["is_explicit"])
    df["album_cover_url"] = df["album_cover_url"].astype(object).fillna("").astype(str).str.strip()

    # 5. Deduplicate same (date, track_id) keeping best (lowest) position
    df = df.sort_values(["date", "position", "popularity"], ascending=[True, True, False])
    slot_dups = int(df.duplicated(subset=["date", "track_id"]).sum())
    if slot_dups > 0:
        df = df.drop_duplicates(subset=["date", "track_id"], keep="first").reset_index(drop=True)
        report.chart_slot_duplicates_removed = slot_dups
        report.cleaning_notes.append(
            f"Resolved {slot_dups} duplicate (date, song, artist) entries by retaining the highest chart rank."
        )

    # 6. Daily playlist completeness checks
    if not df.empty:
        report.date_min = df["date"].min()
        report.date_max = df["date"].max()
        full_range = pd.date_range(report.date_min, report.date_max, freq="D")
        observed = pd.DatetimeIndex(df["date"].unique()).sort_values()
        report.expected_days = len(full_range)
        report.observed_days = len(observed)
        missing_dates = full_range.difference(observed)
        report.missing_snapshot_dates = [d.strftime("%Y-%m-%d") for d in missing_dates]

        counts = df.groupby("date").size()
        incomplete = counts[counts != 50]
        report.incomplete_snapshot_dates = {
            d.strftime("%Y-%m-%d"): int(c) for d, c in incomplete.items()
        }
        if report.missing_snapshot_dates:
            report.cleaning_notes.append(
                f"Detected {len(report.missing_snapshot_dates)} missing snapshot dates; "
                "re-entry logic treats missing snapshot dates separately from genuine chart exits."
            )

    report.clean_rows = len(df)
    return df.reset_index(drop=True), report

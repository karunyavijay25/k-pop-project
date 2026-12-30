"""Unit and integration tests for K-Momentum Intelligence."""

import io
import pandas as pd
import pytest

from src.analytics import (
    compute_album_size_buckets,
    compute_artist_leaderboard,
    compute_artist_momentum_consistency,
    compute_chart_spells,
    compute_cohens_d,
    compute_correlations,
    compute_duration_buckets,
    compute_first_entry_vs_reentry_summary,
    compute_monthly_comeback_trends,
    compute_rank_velocity,
    compute_reentry_tier,
    compute_survival_curve,
    compute_top10_retention_rate,
    detect_iqr_outliers,
    generate_research_summary,
    minmax_0_100,
    run_group_comparison,
)
from src.data_loader import load_and_clean_data


def _make_csv(rows: list[dict]) -> io.BytesIO:
    df = pd.DataFrame(rows)
    return io.BytesIO(df.to_csv(index=False).encode("utf-8"))


def test_real_dataset_loads_and_computes():
    df, report = load_and_clean_data("data/south_korea_top50.csv")
    assert not df.empty
    assert report.raw_rows == 27800
    assert report.exact_duplicates_removed == 16
    assert len(report.missing_snapshot_dates) == 4

    spells, song_summary = compute_chart_spells(df)
    assert not spells.empty
    assert not song_summary.empty
    assert (spells["momentum_score"].between(0, 100)).all()
    assert (song_summary["fandom_score"].between(0, 100)).all()


def test_reentry_vs_missing_snapshot_date():
    # Day 1, Day 2, [Day 3 missing from dataset], Day 4 -> should be 1 continuous spell!
    # Day 5 has another song, so Day 5 is observed, Day 6 song A returns -> genuine re-entry!
    rows = [
        {"date": "01-01-2024", "position": 10, "song": "Song A", "artist": "Artist 1", "popularity": 80, "duration_ms": 180000, "album_type": "single", "total_tracks": 1, "is_explicit": False, "album_cover_url": ""},
        {"date": "02-01-2024", "position": 8, "song": "Song A", "artist": "Artist 1", "popularity": 82, "duration_ms": 180000, "album_type": "single", "total_tracks": 1, "is_explicit": False, "album_cover_url": ""},
        # 03-01-2024 missing completely
        {"date": "04-01-2024", "position": 7, "song": "Song A", "artist": "Artist 1", "popularity": 85, "duration_ms": 180000, "album_type": "single", "total_tracks": 1, "is_explicit": False, "album_cover_url": ""},
        # 05-01-2024 observed with Song B only -> Song A genuinely absent
        {"date": "05-01-2024", "position": 1, "song": "Song B", "artist": "Artist 2", "popularity": 90, "duration_ms": 200000, "album_type": "album", "total_tracks": 10, "is_explicit": True, "album_cover_url": ""},
        # 06-01-2024 Song A returns
        {"date": "06-01-2024", "position": 5, "song": "Song A", "artist": "Artist 1", "popularity": 88, "duration_ms": 180000, "album_type": "single", "total_tracks": 1, "is_explicit": False, "album_cover_url": ""},
    ]
    df, report = load_and_clean_data(_make_csv(rows))
    assert "2024-01-03" in report.missing_snapshot_dates
    spells, summary = compute_chart_spells(df)
    song_a = summary[summary["song"] == "Song A"].iloc[0]
    assert song_a["num_reentries"] == 1
    assert song_a["total_appearances"] == 4


def test_duplicate_and_missing_popularity_handling():
    rows = [
        {"date": "01-01-2024", "position": 5, "song": " Track ", "artist": "Artist X", "popularity": None, "duration_ms": 180000, "album_type": "single", "total_tracks": 1, "is_explicit": False, "album_cover_url": ""},
        {"date": "01-01-2024", "position": 5, "song": " Track ", "artist": "Artist X", "popularity": None, "duration_ms": 180000, "album_type": "single", "total_tracks": 1, "is_explicit": False, "album_cover_url": ""},
    ]
    df, report = load_and_clean_data(_make_csv(rows))
    assert report.exact_duplicates_removed == 1
    assert report.invalid_popularity_count == 1
    assert len(df) == 1


def test_empty_dataframe_guards():
    empty = pd.DataFrame()
    spells, summary = compute_chart_spells(empty)
    assert spells.empty
    assert summary.empty
    assert compute_artist_leaderboard(summary).empty
    assert compute_survival_curve(spells).empty


def test_minmax_0_100_edge_cases():
    empty = pd.Series([], dtype=float)
    assert minmax_0_100(empty).empty

    const = pd.Series([5.0, 5.0, 5.0])
    assert (minmax_0_100(const) == 50.0).all()

    varied = pd.Series([10.0, 20.0, 30.0])
    res = minmax_0_100(varied)
    assert list(res) == [0.0, 50.0, 100.0]


def test_right_censored_spell_flagging():
    rows = [
        {"date": "01-01-2024", "position": 5, "song": "Active", "artist": "A", "popularity": 80, "duration_ms": 180000, "album_type": "single", "total_tracks": 1, "is_explicit": False, "album_cover_url": ""},
        {"date": "02-01-2024", "position": 4, "song": "Active", "artist": "A", "popularity": 82, "duration_ms": 180000, "album_type": "single", "total_tracks": 1, "is_explicit": False, "album_cover_url": ""},
        {"date": "01-01-2024", "position": 10, "song": "Exited", "artist": "B", "popularity": 75, "duration_ms": 180000, "album_type": "single", "total_tracks": 1, "is_explicit": False, "album_cover_url": ""},
    ]
    df, _ = load_and_clean_data(_make_csv(rows))
    spells, _ = compute_chart_spells(df)
    active = spells[spells["song"] == "Active"].iloc[0]
    exited = spells[spells["song"] == "Exited"].iloc[0]
    assert bool(active["is_right_censored"]) is True
    assert bool(exited["is_right_censored"]) is False


def test_cohens_d_and_group_comparison():
    a = pd.Series([10.0, 12.0, 14.0, 16.0])
    b = pd.Series([2.0, 4.0, 6.0, 8.0])
    d = compute_cohens_d(a, b)
    assert d > 0
    comp = run_group_comparison(a, b, "High", "Low", "Momentum")
    assert comp["n_a"] == 4
    assert comp["n_b"] == 4
    assert comp["significant_05"] is True


def test_compute_correlations():
    df = pd.DataFrame({"x": [1, 2, 3, 4, 5], "y": [2, 4, 6, 8, 10], "const": [1, 1, 1, 1, 1]})
    res = compute_correlations(df, [("x", "y"), ("x", "const")])
    assert res.iloc[0]["pearson_r"] == 1.0
    assert bool(res.iloc[0]["significant_05"]) is True
    assert pd.isna(res.iloc[1]["pearson_r"])


def test_detect_iqr_outliers():
    df = pd.DataFrame({"song": ["A", "B", "C", "D", "E"], "score": [10, 11, 12, 13, 95]})
    outliers = detect_iqr_outliers(df, "score")
    assert list(outliers["song"]) == ["E"]
    assert detect_iqr_outliers(pd.DataFrame(), "score").empty


def test_generate_research_summary():
    empty_res = generate_research_summary(pd.DataFrame(), pd.DataFrame(), pd.DataFrame())
    assert "No data" in empty_res["findings"][0]

    df, _ = load_and_clean_data("data/south_korea_top50.csv")
    spells, songs = compute_chart_spells(df)
    artists = compute_artist_leaderboard(songs)
    res = generate_research_summary(spells, songs, artists)
    assert len(res["findings"]) >= 4
    assert len(res["recommendations"]) >= 2


def test_monthly_trends_and_top10_rate():
    assert compute_monthly_comeback_trends(pd.DataFrame()).empty
    assert compute_top10_retention_rate(pd.DataFrame()) == 0.0
    spells = pd.DataFrame({
        "entry_date": pd.to_datetime(["2024-05-01", "2024-05-15", "2024-06-01"]),
        "entry_type": ["First Entry", "Re-entry", "First Entry"],
        "spell_num": [1, 2, 1],
        "momentum_score": [60.0, 80.0, 70.0],
        "peak_rank": [5, 15, 8],
    })
    trends = compute_monthly_comeback_trends(spells)
    assert len(trends) == 3
    assert compute_top10_retention_rate(spells) == 66.7


def test_tier_and_bucket_aggregations():
    songs = pd.DataFrame({
        "track_id": ["a", "b", "c", "d"],
        "num_reentries": [0, 1, 2, 5],
        "total_tracks": [1, 4, 10, 12],
        "duration_min": [2.1, 3.0, 3.8, 2.9],
        "max_momentum_score": [50.0, 60.0, 70.0, 80.0],
    })
    tiers = compute_reentry_tier(songs)
    assert int(tiers["song_count"].sum()) == 4
    alb_b = compute_album_size_buckets(songs)
    assert len(alb_b) == 3
    dur_b = compute_duration_buckets(songs)
    assert len(dur_b) == 3


def test_missing_required_columns_raises():
    bad_csv = _make_csv([{"date": "01-01-2024", "position": 1}])
    with pytest.raises(ValueError, match="Missing required columns"):
        load_and_clean_data(bad_csv)


def test_invalid_positions_removed():
    rows = [
        {"date": "01-01-2024", "position": 0, "song": "Bad0", "artist": "A", "popularity": 80, "duration_ms": 180000, "album_type": "single", "total_tracks": 1, "is_explicit": False, "album_cover_url": ""},
        {"date": "01-01-2024", "position": 51, "song": "Bad51", "artist": "A", "popularity": 80, "duration_ms": 180000, "album_type": "single", "total_tracks": 1, "is_explicit": False, "album_cover_url": ""},
        {"date": "01-01-2024", "position": 1, "song": "Good", "artist": "A", "popularity": 80, "duration_ms": 180000, "album_type": "single", "total_tracks": 1, "is_explicit": False, "album_cover_url": ""},
    ]
    df, report = load_and_clean_data(_make_csv(rows))
    assert report.invalid_position_count == 2
    assert len(df) == 1
    assert df.iloc[0]["song"] == "Good"


def test_rank_velocity_and_artist_consistency():
    df = pd.DataFrame({
        "track_id": ["t1", "t1"],
        "date": pd.to_datetime(["2024-01-01", "2024-01-02"]),
        "position": [10, 4],
    })
    vel = compute_rank_velocity(df)
    assert vel.iloc[1]["rank_velocity"] == 6

    spells = pd.DataFrame({
        "artist": ["A", "A", "B"],
        "spell_num": [1, 2, 1],
        "momentum_score": [60.0, 80.0, 50.0],
    })
    cons = compute_artist_momentum_consistency(spells)
    assert list(cons["artist"]) == ["A"]
    assert cons.iloc[0]["avg_momentum"] == 70.0

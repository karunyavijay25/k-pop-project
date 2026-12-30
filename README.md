<<<<<<< HEAD
# K-Momentum Intelligence

**Comeback Momentum, Chart Re-Entry & Fandom Intensity Analysis of South Korea Top 50 Playlist**

## Project Introduction & Problem Statement
Daily music charts reflect both organic listener discovery and organized fandom mobilization. In South Korea's Top 50 playlist, tracks frequently exit and re-enter the chart following promotional cycles, viral moments, or coordinated streaming pushes. K-Momentum Intelligence quantifies these comeback dynamics, separating genuine chart exits from missing snapshot dates, measuring comeback momentum and sustainability, and inferring behavioral fandom intensity proxies.

## Objectives
- Detect genuine chart re-entries while accounting for missing daily snapshot dates.
- Quantify comeback momentum ($M$) and compare re-entries against initial chart debuts.
- Model post-comeback sustainability, rank decay speed, and survival-style retention.
- Evaluate content attributes (single vs. album, explicit vs. clean, duration, album size) with statistical significance testing.
- Rank songs and artists using a transparent Fandom Intensity Proxy ($F$).

## Technology Stack
- **Python 3.11+**
- **Streamlit** (Interactive web application)
- **Pandas & NumPy** (Data processing & vectorized analytics)
- **Plotly Express & Graph Objects** (Interactive visualizations)
- **SciPy & Statsmodels** (Statistical hypothesis testing & correlations)

## Dataset Description
South Korea Top 50 daily playlist snapshots (`data/south_korea_top50.csv`, 27,800 raw rows spanning `2024-05-18` to `2025-11-27`, 555 observed days across a 559-day span).
Columns: `date`, `position`, `song`, `artist`, `popularity`, `duration_ms`, `album_type`, `total_tracks`, `is_explicit`, `album_cover_url`.

## Methodology & KPI Formulas
- **Re-entry Detection**: A re-entry occurs when a normalized `(song, artist)` pair returns after at least one complete *observed* day of absence.
- **Momentum Spike Score**:
  $$M = 0.40R + 0.30P + 0.30S$$
  where $R$ = normalized rank improvement, $P$ = normalized popularity increase, $S$ = normalized short-term retention (0–100).
- **Fandom Intensity Proxy Score**:
  $$F = 0.35E + 0.30M + 0.20G + 0.15V$$
  where $E$ = normalized re-entry frequency, $M$ = normalized comeback momentum, $G$ = normalized rank recovery speed, $V$ = normalized popularity spike sharpness (0–100).

## Installation & Execution
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Dashboard Modules
1. **Executive Overview**: High-level KPIs, daily chart activity, top comeback artists, recent highlights.
2. **Chart Re-entry Intelligence**: Re-entry count & gap distributions, searchable song-level rank trajectories.
3. **Comeback Momentum Analysis**: First-entry vs. re-entry comparisons, 7-day rank movement, popularity spikes.
4. **Momentum Sustainability**: Configurable survival-style retention curves, rank decay speed, volatility.
5. **Content Attribute Analysis**: Single vs. album, explicit vs. clean, duration & album size relationships.
6. **Fandom Intensity Leaderboard**: Top 10/20 songs and artist rankings with behavioral proxy disclaimer.
7. **Statistical Insights**: Pearson/Spearman correlations, Mann-Whitney U & Welch's t-tests, IQR outlier detection.
8. **Research Reports & Export**: Automated findings, data quality report, CSV/Excel/Markdown downloads.

## Research Limitations
- Fandom Intensity Proxy ($F$) is inferred solely from Top 50 playlist behavior and does not directly measure fan counts or prove causality.
- Playlist popularity (0–100) is a platform-derived composite metric rather than raw stream counts.
=======
# k-pop-project
>>>>>>> f684a8534314296cb3847815117dcc96d9ad0430

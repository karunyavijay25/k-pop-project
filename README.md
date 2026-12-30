# K-Momentum Intelligence

**Comeback Momentum, Chart Re-Entry & Fandom Intensity Analysis of South Korea Top 50 Playlist**

## Project Overview
K-Momentum Intelligence is a production-quality music analytics platform that analyzes daily South Korea Top 50 playlist snapshots to quantify chart re-entries, comeback momentum, post-comeback sustainability, content attribute effects, and behavioral fandom intensity proxies.

## Problem Statement
Daily music charts reflect both organic listener discovery and organized fandom mobilization. In South Korea's Top 50 playlist, tracks frequently exit and re-enter the chart following promotional cycles, viral moments, or coordinated streaming pushes. Distinguishing genuine chart exits from missing daily snapshots—and quantifying the strength and durability of each comeback—requires a rigorous, reproducible analytical pipeline.

## Architecture
```text
├── app.py                  # Streamlit entry point, custom sidebar, global filters, page routing
├── requirements.txt        # Pinned Python dependencies
├── .gitignore              # GitHub-ready exclusions (.venv, __pycache__, .DS_Store, .env)
├── data/
│   └── south_korea_top50.csv
├── src/
│   ├── data_loader.py      # Schema validation, normalization, deduplication, DataQualityReport
│   ├── analytics.py        # Re-entry detection, Momentum (M), Fandom Proxy (F), Survival, Stats
│   ├── theme.py            # Dark editorial theme (#09090F / #10101A / #181824), KPI & song cards
│   └── pages.py            # 8 interactive dashboard modules
└── tests/
    └── test_analytics.py   # Pytest unit & integration suite
```

## Technology Stack
- **Python 3.11+**
- **Streamlit** (Interactive web application & caching)
- **Pandas & NumPy** (Vectorized data processing & analytical engine)
- **Plotly Express & Graph Objects** (Interactive dark-themed visualizations)
- **SciPy & Statsmodels** (Hypothesis testing, correlations, outlier detection)

## Analytical Methodology & KPI Definitions
- **Observed-Date Re-entry Detection**: A re-entry occurs when a normalized `(song, artist)` pair returns after at least one complete *observed* day of absence. Missing snapshot dates are excluded from the observed-date index so they never trigger false exits. Spells extending to the final snapshot date are flagged as `is_right_censored` to prevent look-ahead bias.
- **Momentum Spike Score ($M$)**:
  $$M = 0.40R + 0.30P + 0.30S$$
  where $R$ = normalized rank improvement, $P$ = normalized popularity increase, $S$ = normalized short-term retention (0–100).
- **Fandom Intensity Proxy ($F$)**:
  $$F = 0.35E + 0.30M + 0.20G + 0.15V$$
  where $E$ = normalized re-entry frequency, $M$ = normalized comeback momentum, $G$ = normalized rank recovery speed, $V$ = normalized popularity spike sharpness (0–100).

## Installation & Execution
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Screenshots
> Add screenshots of the deployed dashboard here (e.g., `docs/overview.png`, `docs/reentry_intelligence.png`, `docs/fandom_leaderboard.png`).

## Limitations
- **Behavioral Proxy**: Fandom Intensity Proxy ($F$) is inferred strictly from Top 50 playlist behavior and does not directly measure fan counts or prove causality.
- **Platform Metric**: Popularity (0–100) is a platform-derived composite index rather than raw stream counts.
- **Right-Censoring**: Active chart spells at the end of the dataset window have incomplete retention durations.

# 🎵 K-Momentum Intelligence

### Comeback Momentum, Chart Re-Entry & Fandom Intensity Analysis of South Korea Top 50 Playlist

\<p align="center">   \<strong>A Data-Driven Music Analytics Platform for Understanding Chart Comebacks, Momentum, Sustainability and Fandom Behaviour\</strong> \</p>

\<p align="center">   \<img src="[https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge\&logo=python\&logoColor=white)" alt="Python"/>   \<img src="[https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=for-the-badge\&logo=streamlit\&logoColor=white)" alt="Streamlit"/>   \<img src="[https://img.shields.io/badge/Pandas-Analytics-150458?style=for-the-badge&logo=pandas](https://img.shields.io/badge/Pandas-Analytics-150458?style=for-the-badge\&logo=pandas)" alt="Pandas"/>   \<img src="[https://img.shields.io/badge/Plotly-Visualisation-3F4F75?style=for-the-badge&logo=plotly](https://img.shields.io/badge/Plotly-Visualisation-3F4F75?style=for-the-badge\&logo=plotly)" alt="Plotly"/>   \<img src="[https://img.shields.io/badge/Status-Active_Development-orange?style=for-the-badge](https://img.shields.io/badge/Status-Active_Development-orange?style=for-the-badge)" alt="Project status"/> \</p>

---

## 1. Project Overview

**K-Momentum Intelligence** is an interactive music analytics platform designed to investigate the behaviour of songs appearing in South Korea's Top 50 playlist over time.

Rather than simply identifying the most popular songs, the platform examines how tracks enter, leave, and return to the chart. It investigates whether returning tracks experience stronger momentum, how long they maintain their positions, and whether repeated chart activity can provide measurable behavioural signals associated with fandom engagement.

The system transforms daily chart snapshots into structured analytical insights using data processing, statistical techniques, time-series comparisons, and interactive visualisations.

### What makes this project different?

Traditional chart dashboards primarily focus on rankings and popularity. K-Momentum Intelligence goes further by examining:

- **Chart Re-Entry:** Which songs disappear and subsequently return?
- **Comeback Momentum:** How strongly does a song perform after returning?
- **Chart Sustainability:** How long can a returning song maintain its chart presence?
- **Content Characteristics:** How do song and album attributes relate to chart performance?
- **Fandom Intensity:** Can repeated comebacks and performance spikes act as behavioural indicators of fandom activity?

The objective is to develop a reproducible analytical framework for understanding chart dynamics rather than treating chart position as the only measure of musical performance.

---

## 2. Problem Statement

Music chart performance is influenced by several factors, including listener discovery, promotional activities, viral exposure, release schedules, and organised fandom engagement.

A song may disappear from a chart and return days or weeks later. However, a simple comparison of daily positions cannot adequately explain the nature of these comebacks.

Several analytical challenges arise:

1. A missing chart snapshot must not automatically be interpreted as a song leaving the chart.
2. Songs need consistent identification even when their names or artist strings contain formatting differences.
3. A comeback should be evaluated using more than its immediate ranking.
4. Short-term performance improvements should be distinguished from sustained chart presence.
5. Repeated re-entries and popularity changes may provide behavioural signals, but they cannot independently prove coordinated fandom activity.

**K-Momentum Intelligence addresses these challenges through an observed-date analytical pipeline, quantitative scoring models, and interactive research dashboards.**

---

## 3. Project Objectives

| Objective               | Description                                                          |
| ----------------------- | -------------------------------------------------------------------- |
| Re-Entry Detection      | Identify songs returning after an observed absence.                  |
| Momentum Measurement    | Quantify changes in ranking, popularity and short-term retention.    |
| Sustainability Analysis | Evaluate post-comeback chart survival and stability.                 |
| Content Analysis        | Investigate relationships between song attributes and performance.   |
| Fandom Intelligence     | Develop a behavioural proxy using observable chart patterns.         |
| Statistical Research    | Examine distributions, correlations, outliers and group differences. |
| Interactive Reporting   | Present findings through a multi-page analytical dashboard.          |

---

## 4. System Architecture

The application follows a modular architecture that separates data ingestion, analytical computation, visual presentation, and application navigation.

```mermaid
flowchart TD
    A["South Korea Top 50 CSV Dataset"] --> B["Data Loader"]
    B --> C["Schema Validation"]
    C --> D["Data Cleaning and Normalisation"]
    D --> E["Validated Dataset"]
    E --> F["Analytics Engine"]

    F --> G["Re-Entry Detection"]
    F --> H["Momentum Analysis"]
    F --> I["Sustainability Analysis"]
    F --> J["Fandom Proxy"]
    F --> K["Statistical Analysis"]

    G --> L["Streamlit Dashboard"]
    H --> L
    I --> L
    J --> L
    K --> L

    L --> M["Interactive Charts"]
    L --> N["KPI Cards"]
    L --> O["Research Insights"]
    L --> P["Reports"]
```

### Architecture Components

| Component        | Responsibility                                                             |
| ---------------- | -------------------------------------------------------------------------- |
| `app.py`         | Application entry point, navigation, global filters and page routing.      |
| `data_loader.py` | Dataset ingestion, validation, cleaning and quality reporting.             |
| `analytics.py`   | Re-entry detection, momentum, sustainability and statistical calculations. |
| `theme.py`       | Centralised visual theme, styling and reusable UI components.              |
| `pages.py`       | Interactive analytical dashboard pages.                                    |
| `tests/`         | Unit and integration tests for analytical functionality.                   |

---

## 5. Analytical Workflow

The analytical pipeline converts raw playlist snapshots into interpretable chart behaviour indicators.

```mermaid
flowchart TD
    A["Raw Daily Playlist Snapshots"] --> B["Validate Required Columns"]
    B --> C["Clean Missing and Invalid Values"]
    C --> D["Normalise Song and Artist Names"]
    D --> E["Create Unique Song-Artist Identifier"]
    E --> F["Build Observed-Date Timeline"]
    F --> G["Identify Chart Presence Spells"]
    G --> H["Detect Genuine Re-Entries"]
    H --> I["Calculate Comeback Metrics"]
    I --> J["Calculate Momentum and Fandom Proxy"]
    J --> K["Evaluate Sustainability"]
    K --> L["Statistical Analysis"]
    L --> M["Interactive Dashboard and Reports"]
```

### Data Quality and Preprocessing

The data loader is responsible for preparing consistent analytical records.

Key preprocessing operations include:

- Validating required dataset columns.
- Normalising song and artist identifiers.
- Handling missing and duplicate records.
- Converting duration from milliseconds into minutes.
- Validating popularity values against the expected 0–100 range.
- Checking daily playlist snapshot completeness.
- Producing a data quality report.

### Expected Dataset Schema

| Column            | Description                    | Data Type |
| ----------------- | ------------------------------ | --------- |
| `date`            | Playlist snapshot date         | Date      |
| `position`        | Song's chart position          | Integer   |
| `song`            | Track title                    | String    |
| `artist`          | Performing artist              | String    |
| `popularity`      | Platform popularity indicator  | Numeric   |
| `duration_ms`     | Track duration in milliseconds | Integer   |
| `album_type`      | Album or single classification | String    |
| `total_tracks`    | Number of tracks in the album  | Integer   |
| `is_explicit`     | Explicit content indicator     | Boolean   |
| `album_cover_url` | Album artwork URL              | String    |

---

## 6. Core Analytical Methodology

### 6.1 Observed-Date Chart Re-Entry Detection

A chart re-entry occurs when a song returns to the Top 50 after being absent for at least one complete observed chart date.

A critical distinction is made between:

- **Observed absence:** The chart was recorded, but the song was not present.
- **Missing snapshot:** No chart observation exists for that date.

Missing snapshots are excluded from the observed-date timeline and are not treated as evidence of chart exits.

**Illustration:**

```text
Observed chart dates:

Day 1       Day 2       Day 3       Day 4       Day 5
  ✓           ✓           ✕           ✕           ✓

Song A:
  12          18          --          --          9

Interpretation:
  Initial chart presence
          ↓
  Observed absence
          ↓
  Return on Day 5
          ↓
  Genuine chart re-entry
```

The system also identifies active chart spells at the end of the dataset window as right-censored observations. Their final retention duration is incomplete and should not be treated as a confirmed completed spell.

### 6.2 Comeback Momentum Score (M)

The Momentum Spike Score measures the strength of a song's performance following a chart re-entry.

[
M = 0.40R + 0.30P + 0.30S
]

Where:

| Variable | Component                       | Weight |
| -------- | ------------------------------- | -----: |
| R        | Normalised rank improvement     |    40% |
| P        | Normalised popularity increase  |    30% |
| S        | Normalised short-term retention |    30% |

**Interpretation:**

- Higher rank improvement indicates stronger upward chart movement.
- Higher popularity increase indicates a stronger popularity change.
- Higher short-term retention indicates that the comeback was maintained beyond its initial appearance.

The final score is designed to range from 0 to 100 when all component inputs are consistently normalised to that range.

### Momentum Score – Conceptual Representation

```mermaid
flowchart TD
    A["Comeback Event"] --> B["Rank Improvement (R)"]
    A --> C["Popularity Increase (P)"]
    A --> D["Short-Term Retention (S)"]

    B --> E["R × 0.40"]
    C --> F["P × 0.30"]
    D --> G["S × 0.30"]

    E --> H["Weighted Score"]
    F --> H
    G --> H

    H --> I["Momentum Score (M): 0–100"]
```

### 6.3 Fandom Intensity Proxy (F)

The Fandom Intensity Proxy estimates observable behavioural signals that may be associated with repeated chart engagement.

[
F = 0.35E + 0.30M + 0.20G + 0.15V
]

Where:

| Variable | Component                             | Weight |
| -------- | ------------------------------------- | -----: |
| E        | Normalised re-entry frequency         |    35% |
| M        | Normalised comeback momentum          |    30% |
| G        | Normalised rank recovery speed        |    20% |
| V        | Normalised popularity spike sharpness |    15% |

**Why use a proxy?**

Direct fandom activity data, such as individual fan counts or coordinated streaming records, is not available in the playlist dataset.

Therefore, the model uses observable chart patterns as indirect indicators.

A high score indicates stronger observed comeback-related chart behaviour. It does not establish the actual size of a fandom or prove coordinated streaming activity.

### Fandom Proxy – Conceptual Representation

```mermaid
flowchart TD
    A["Observed Chart Behaviour"] --> B["Re-Entry Frequency"]
    A --> C["Comeback Momentum"]
    A --> D["Rank Recovery Speed"]
    A --> E["Popularity Spike"]

    B --> F["Weighted Combination"]
    C --> F
    D --> F
    E --> F

    F --> G["Fandom Intensity Proxy"]
    G --> H["Behavioural Indicator: 0–100"]
```

### 6.4 Chart Sustainability

Momentum measures the strength of a comeback. Sustainability examines whether that performance continues.

The sustainability analysis considers:

- Post-comeback chart retention.
- Duration of chart presence.
- Rank deterioration following re-entry.
- Stability of subsequent chart positions.
- Volatility in popularity and ranking.
- Right-censored chart spells.

A strong comeback does not necessarily imply long-term sustainability. A track may return with a significant ranking improvement but leave the chart shortly afterwards.

---

## 7. Dashboard Modules

The application is organised into eight analytical modules.

| Module               | Main Analytical Focus                                       |
| -------------------- | ----------------------------------------------------------- |
| Executive Overview   | Overall chart performance and key indicators.               |
| Chart Re-Entry       | Re-entry events, comeback frequency and return gaps.        |
| Momentum Analysis    | Ranking improvements and popularity changes.                |
| Sustainability       | Retention, chart survival and performance stability.        |
| Content Analysis     | Album type, duration, track count and explicit content.     |
| Fandom Intelligence  | Fandom proxy scores and behavioural patterns.               |
| Statistical Insights | Correlations, distributions, outliers and hypothesis tests. |
| Research Reports     | Consolidated analytical findings and summaries.             |

### Suggested Visualisation Catalogue

| Dashboard            | Recommended Visualisations                                           |
| -------------------- | -------------------------------------------------------------------- |
| Executive Overview   | KPI cards, time-series chart, top comeback leaderboard.              |
| Chart Re-Entry       | Re-entry timeline, return-gap distribution, event frequency chart.   |
| Momentum Analysis    | Momentum leaderboard, rank-change bar chart, popularity trend.       |
| Sustainability       | Retention curves, rank decay line chart, stability comparison.       |
| Content Analysis     | Box plots, category comparisons, duration distribution.              |
| Fandom Intelligence  | Proxy leaderboard, component contribution chart, artist comparisons. |
| Statistical Insights | Correlation heatmap, histograms, box plots, statistical results.     |
| Research Reports     | Summary tables, key findings and downloadable reports.               |

---

## 8. Technology Stack

| Technology           | Purpose                                       |
| -------------------- | --------------------------------------------- |
| Python 3.11+         | Core programming language.                    |
| Streamlit            | Interactive dashboard development.            |
| Pandas               | Data cleaning and manipulation.               |
| NumPy                | Numerical computation and score calculations. |
| Plotly Express       | Interactive statistical visualisations.       |
| Plotly Graph Objects | Custom analytical charts.                     |
| SciPy                | Statistical testing and analysis.             |
| Statsmodels          | Statistical modelling and inference.          |
| Pytest               | Automated testing and validation.             |

---

## 9. Project Structure

```text
K-POP Project/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── data/
│   └── south_korea_top50.csv
│
├── src/
│   ├── __init__.py
│   ├── data_loader.py
│   ├── analytics.py
│   ├── theme.py
│   └── pages.py
│
└── tests/
    ├── test_analytics.py
    └── test_data_loader.py
```

---

## 10. Installation and Execution

### Prerequisites

- Python 3.11 or later.
- pip package manager.
- Git.
- A compatible desktop browser.

### Step 1 – Clone the Repository

```bash
git clone https://github.com/karunyavijay25/k-pop-project.git
cd k-pop-project
```

### Step 2 – Create a Virtual Environment

```bash
python3 -m venv .venv
```

### Step 3 – Activate the Environment

**macOS / Linux**

```bash
source .venv/bin/activate
```

**Windows**

```bash
.venv\Scripts\activate
```

### Step 4 – Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5 – Launch the Dashboard

```bash
streamlit run app.py
```

Open the local application in your browser at:

```text
http://localhost:8501
```

---

## 11. Testing and Validation

The project uses Pytest to validate analytical functionality and reduce the risk of incorrect results.

Example test execution:

```bash
pytest -q
```

Important testing areas include:

- Dataset schema validation.
- Missing-value and duplicate handling.
- Song and artist normalisation.
- Re-entry detection across observed dates.
- Missing snapshot handling.
- Momentum score calculations.
- Fandom proxy calculations.
- Right-censoring behaviour.
- Sustainability calculations.
- Statistical analysis edge cases.

Analytical outputs should be reproducible for the same validated dataset and configuration.

---

## 12. Research Questions

The project is designed to investigate the following research questions:

**RQ1:** How frequently do songs re-enter the South Korea Top 50 playlist after observed chart exits?

**RQ2:** Do returning songs demonstrate measurable improvements in chart position and popularity?

**RQ3:** Is stronger comeback momentum associated with longer post-comeback chart retention?

**RQ4:** Do single releases and album tracks exhibit different chart re-entry patterns?

**RQ5:** Are album size, song duration and explicit content associated with differences in chart performance?

**RQ6:** Can repeated re-entry events, rank recovery and popularity spikes be combined into a useful behavioural fandom intensity proxy?

These questions provide a foundation for exploratory and statistical analysis. Associations should not automatically be interpreted as causal relationships.

---

## 13. Limitations and Research Considerations

### Fandom Proxy Limitation

The Fandom Intensity Proxy is derived from chart behaviour. It does not directly measure fan populations, individual listening behaviour, or organised streaming campaigns.

### Popularity Metric Limitation

Popularity is a platform-derived composite metric ranging from 0 to 100, not a direct measurement of raw streaming counts.

### Missing Snapshot Limitation

Unobserved dates cannot be treated as confirmed chart exits. Re-entry detection is therefore based on the sequence of available chart observations.

### Right-Censoring Limitation

Songs still present on the final observed date have incomplete chart-spell durations. Their retention should be treated as right-censored rather than as a completed duration.

### Correlation and Causality

Observed relationships between chart behaviour and content characteristics do not establish that one factor caused another.

### Dataset Scope

The analysis is restricted to the supplied South Korea Top 50 playlist snapshots and the attributes available within that dataset. Findings should not automatically be generalised to all Korean music charts or the entire music industry.

---

## 14. Future Enhancements

Potential future improvements include:

- Artist-level comeback intelligence.
- Interactive song-level performance timelines.
- More advanced survival analysis.
- Statistical significance testing for content comparisons.
- Predictive modelling of future chart returns.
- Exportable PDF and CSV research reports.
- Automated dataset updates.
- Expanded analysis across additional Korean music charts.
- More detailed comparison of comeback patterns across release periods.

---

## 15. Project Information

**Project Name:** K-Momentum Intelligence

**Domain:** Music Analytics | Data Science | Statistical Analysis

**Dataset:** South Korea Top 50 Playlist Daily Snapshots

**Development Stack:** Python, Streamlit, Pandas, NumPy, Plotly, SciPy and Statsmodels

**Repository:** [K-Momentum Intelligence – GitHub](https://github.com/karunyavijay25/k-pop-project)

---

## 16. Conclusion

K-Momentum Intelligence presents an analytical approach to understanding the dynamic nature of music chart performance.

By combining observed-date re-entry detection, weighted comeback momentum, post-comeback sustainability and behavioural fandom indicators, the platform provides a deeper perspective on how songs move through the South Korea Top 50 playlist.

The project demonstrates how data science and statistical analysis can transform raw music chart snapshots into structured, interpretable and interactive research insights.

**Beyond the chart position: understand the comeback, measure the momentum, and investigate the behaviour behind the numbers.** 🎧

Rebuild my entire README.md for **K-Momentum Intelligence**. The current documentation is too shallow. I need a detailed, technically rich, professional research-grade project README that explains the complete system, analytical logic, data flow, calculations, and expected outputs.

Do not simply add headings and badges. Explain the actual project in depth.

# PROJECT IDENTITY

Project: K-Momentum Intelligence

Subtitle: Comeback Momentum, Chart Re-Entry & Fandom Intensity Analysis of South Korea Top 50 Playlist.

Purpose: Analyse daily South Korea Top 50 playlist snapshots to understand song chart entries, exits, re-entries, comeback performance, momentum, sustainability and behavioural fandom intensity indicators.

# REQUIRED README CONTENT

## 1. Professional Project Introduction
Explain:
- What K-Momentum Intelligence is.
- Why music chart re-entry behaviour deserves analysis.
- What analytical problem it solves.
- How it differs from an ordinary music chart dashboard.
- Who can benefit from this platform.
- Its research and practical significance.

## 2. Problem Definition and Research Motivation
Explain the difficulties in analysing daily chart snapshots:
- Repeated song appearances.
- Temporary chart exits.
- Missing observation dates.
- Inconsistent song and artist names.
- Short-term popularity spikes.
- Comeback sustainability.
- Distinguishing chart behaviour from actual fandom activity.

Explain why a rigorous analytical pipeline is necessary.

## 3. Research Objectives and Research Questions
Include detailed objectives and clearly numbered research questions (RQ1–RQ8). Include questions related to:
- Re-entry frequency.
- Comeback momentum.
- Rank recovery.
- Post-comeback retention.
- Chart sustainability.
- Album and single comparisons.
- Song duration and content attributes.
- Fandom intensity proxy.

## 4. Complete System Architecture

Create a detailed Mermaid architecture diagram showing:

Dataset
→ Data ingestion
→ Schema validation
→ Data cleaning
→ Song-artist normalisation
→ Duplicate handling
→ Observed-date timeline
→ Chart presence spell identification
→ Re-entry detection
→ Feature engineering
→ Analytical scoring
→ Statistical testing
→ Dashboard visualisation
→ Research reports.

Explain the responsibility of every architectural component.

## 5. Complete End-to-End Data Flow

Create a separate detailed Mermaid flowchart explaining exactly how a raw CSV becomes analytical results.

For each stage explain:
- Input.
- Processing.
- Output.
- Why that stage is necessary.

Include examples of raw records and cleaned records using illustrative values clearly labelled as examples.

## 6. Dataset Documentation

Explain the dataset, its expected schema and the purpose of every column.

Include:
- Column name.
- Data type.
- Description.
- Validation rules.
- Analytical usage.

Explain daily Top 50 snapshots and how each observation contributes to longitudinal analysis.

Do not invent dataset statistics.

## 7. Data Preprocessing and Quality Control

Explain:
- Required-column validation.
- Date parsing.
- Song and artist normalisation.
- Unique song-artist identity.
- Missing-value handling.
- Duplicate removal.
- Popularity validation.
- Position validation.
- Duration conversion.
- Snapshot completeness checks.
- DataQualityReport.

Show the preprocessing flow using a diagram.

## 8. Core Analytical Engine – Detailed Explanation

This is the most important section.

### A. Chart Entry and Exit Detection
Explain how chart presence spells are constructed for each song-artist pair.

Include a clear example timeline.

Explain the difference between:
- Initial entry.
- Continuous chart presence.
- Observed exit.
- Re-entry.
- Missing snapshot.
- Right-censored chart spell.

Explain why missing dates must not be interpreted as confirmed chart exits.

### B. Re-Entry Metrics
Explain:
- Total re-entry events.
- Number of unique returning songs.
- Re-entry frequency.
- Return gap.
- First and subsequent comeback events.
- Artist-level re-entry patterns.

Show illustrative examples and explain how these metrics are interpreted.

### C. Comeback Momentum Score

Use the project's exact methodology:

M = 0.40R + 0.30P + 0.30S

Explain each variable in detail:

R = Normalised rank improvement.
P = Normalised popularity increase.
S = Normalised short-term retention.

Explain the direction of ranking improvement, normalisation to 0–100, weighting, interpretation and limitations.

Include a numerical worked example with clearly labelled hypothetical values.

### D. Fandom Intensity Proxy

Use the exact methodology:

F = 0.35E + 0.30M + 0.20G + 0.15V

Explain:

E = Normalised re-entry frequency.
M = Normalised comeback momentum.
G = Normalised rank recovery speed.
V = Normalised popularity spike sharpness.

Include a detailed hypothetical calculation.

Explain why this is a behavioural proxy and not a direct measure of actual fandom size, coordinated streaming or fan counts.

### E. Sustainability Analysis
Explain:
- Post-comeback chart retention.
- Chart spell duration.
- Rank decay.
- Position stability.
- Volatility.
- Survival analysis concepts.
- Right-censoring.

Explain the difference between a strong comeback and a sustainable comeback.

### F. Content Attribute Analysis
Explain how the project investigates:
- Single versus album tracks.
- Total album tracks.
- Song duration.
- Explicit versus clean content.
- Relationships between attributes and chart behaviour.

Do not claim causal relationships.

## 9. Statistical Analysis

Document the actual statistical methods supported by the code.

Potential topics to verify in the source:
- Descriptive statistics.
- Correlation analysis.
- Distribution analysis.
- IQR outlier detection.
- Hypothesis testing.
- Group comparisons.
- Statistical significance.

For each implemented method, explain its purpose, inputs, output and interpretation.

Do not claim an analysis is implemented if the code does not support it.

## 10. Dashboard – Explain All Eight Pages

Create a detailed subsection for each page:

1. Executive Overview
2. Chart Re-Entry
3. Momentum Analysis
4. Sustainability
5. Content Analysis
6. Fandom Intelligence
7. Statistical Insights
8. Research Reports

For every page explain:
- Its purpose.
- What the user can investigate.
- Available KPIs.
- Filters.
- Charts and visualisations.
- How to interpret the findings.

Inspect the actual source code to ensure this matches the implementation.

## 11. Interactive User Journey

Create a Mermaid user journey diagram:

Open Application
→ Upload CSV
→ Validate Dataset
→ View Data Quality
→ Apply Global Filters
→ Navigate Analytical Modules
→ Investigate Comeback Behaviour
→ Compare Momentum and Sustainability
→ Explore Fandom Proxy
→ Review Statistical Findings
→ Export Research Results.

Explain what the user sees and does at every stage.

## 12. Technology Stack and Technical Design

Explain the purpose of every dependency and why it is used.

Include:
- Python.
- Streamlit.
- Pandas.
- NumPy.
- Plotly.
- SciPy.
- Statsmodels.
- Pytest.

Only document dependencies actually present in requirements.txt.

## 13. Project Directory Structure

Explain every major file and its responsibility. Verify actual filenames before documenting them.

## 14. Installation and Execution

Provide complete commands for macOS, Linux and Windows.

Explain environment setup, dependency installation, application launch and dataset upload.

## 15. Testing and Validation

Explain the actual tests available in the tests directory.

Include:
- What is tested.
- Why it matters.
- How to run tests.
- How analytical correctness is verified.

Do not invent test counts or pass percentages.

## 16. Research Limitations and Assumptions

Discuss:
- Dataset coverage.
- Popularity metric limitations.
- Missing observations.
- Right-censoring.
- Fandom proxy limitations.
- Correlation versus causation.
- Normalisation and weighting assumptions.

## 17. Future Research and Development

Include realistic extensions such as:
- Artist-level comeback comparisons.
- Advanced survival modelling.
- Time-series forecasting.
- Expanded music chart datasets.
- Automated data collection.
- More sophisticated statistical models.

Clearly distinguish existing functionality from proposed enhancements.

## 18. Conclusion

Write a strong research-oriented conclusion explaining the value of combining chart re-entry, comeback momentum, sustainability and behavioural fandom indicators.

# VISUAL PRESENTATION

I want a premium professional documentation experience, not an overdecorated README.

Use:
- A refined project title section.
- A concise subtitle.
- A restrained navy, white and muted violet visual identity.
- Clear section hierarchy.
- Detailed Mermaid diagrams.
- Analytical formula blocks.
- Data schema tables.
- Worked calculation examples.
- A compact dashboard screenshot gallery using actual available screenshots.
- Consistent spacing and readable layouts.

Use approximately 4–6 meaningful diagrams where they genuinely explain the system.

Avoid:
- Excessive badges.
- Random emojis.
- Repeated explanations.
- Huge decorative banners.
- Empty sections.
- Generic filler text.
- Fake statistics or invented screenshots.

# STRICT ACCURACY REQUIREMENTS

Before writing, inspect:
- app.py
- src/data_loader.py
- src/analytics.py
- src/pages.py
- src/theme.py
- requirements.txt
- tests/

Use the actual code as the source of truth.

Preserve the exact analytical formulas and existing implementation. If a metric is not fully implemented, explain it as a proposed method rather than presenting it as a completed feature.

Do not modify the application code.

Finally, replace README.md with the complete documentation, verify all Mermaid syntax and Markdown formatting, and report what sections were added.

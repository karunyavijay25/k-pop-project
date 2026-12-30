"""UI theme, custom CSS, KPI card components, and Plotly styling."""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

PALETTE = {
    "bg": "#0B0B12",
    "sidebar": "#12121D",
    "card": "#191925",
    "border": "#262638",
    "primary": "#A78BFA",
    "secondary": "#22D3EE",
    "highlight": "#F472B6",
    "text": "#F8FAFC",
    "muted": "#94A3B8",
}

CHART_COLORS = ["#A78BFA", "#22D3EE", "#F472B6", "#34D399", "#FBBF24", "#818CF8"]


def inject_custom_css() -> None:
    """Inject production dark editorial CSS into Streamlit."""
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        html, body, [class*="css"] {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            background-color: {PALETTE['bg']};
            color: {PALETTE['text']};
        }}

        .stApp {{
            background-color: {PALETTE['bg']};
        }}

        section[data-testid="stSidebar"] {{
            background-color: {PALETTE['sidebar']};
            border-right: 1px solid {PALETTE['border']};
        }}

        .block-container {{
            padding-top: 1.5rem;
            padding-bottom: 2.5rem;
            max-width: 1400px;
        }}

        .kpi-card {{
            background-color: {PALETTE['card']};
            border: 1px solid {PALETTE['border']};
            border-radius: 12px;
            padding: 1.1rem 1.25rem;
            transition: border-color 0.2s ease, transform 0.15s ease;
            height: 100%;
        }}

        .kpi-card:hover {{
            border-color: {PALETTE['primary']};
            transform: translateY(-2px);
        }}

        .kpi-label {{
            font-size: 0.75rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: {PALETTE['muted']};
            margin-bottom: 0.35rem;
        }}

        .kpi-value {{
            font-size: 1.65rem;
            font-weight: 700;
            color: {PALETTE['text']};
            line-height: 1.2;
        }}

        .kpi-sub {{
            font-size: 0.8rem;
            color: {PALETTE['secondary']};
            margin-top: 0.3rem;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }}

        .section-header {{
            font-size: 1.1rem;
            font-weight: 600;
            color: {PALETTE['text']};
            margin: 1.25rem 0 0.75rem 0;
            padding-bottom: 0.4rem;
            border-bottom: 1px solid {PALETTE['border']};
        }}

        .insight-box {{
            background-color: {PALETTE['card']};
            border-left: 3px solid {PALETTE['primary']};
            border-radius: 8px;
            padding: 0.9rem 1.1rem;
            margin-bottom: 0.75rem;
            color: {PALETTE['text']};
            font-size: 0.92rem;
            line-height: 1.5;
        }}

        .disclaimer-box {{
            background-color: rgba(167, 139, 250, 0.08);
            border: 1px solid rgba(167, 139, 250, 0.25);
            border-radius: 8px;
            padding: 0.85rem 1rem;
            color: {PALETTE['muted']};
            font-size: 0.85rem;
            margin-bottom: 1rem;
        }}

        /* Hide default Streamlit branding */
        #MainMenu {{visibility: hidden;}}
        footer {{visibility: hidden;}}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(label: str, value: str, sub: str = "") -> None:
    """Render a styled KPI card."""
    sub_html = f'<div class="kpi-sub">{sub}</div>' if sub else ""
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def style_plotly_fig(fig: go.Figure, title: str = "", height: int = 400) -> go.Figure:
    """Apply consistent dark editorial styling to any Plotly figure."""
    fig.update_layout(
        title=dict(text=title, font=dict(size=15, color=PALETTE["text"], family="Inter")),
        paper_bgcolor=PALETTE["card"],
        plot_bgcolor=PALETTE["card"],
        font=dict(color=PALETTE["muted"], family="Inter", size=12),
        height=height,
        margin=dict(l=48, r=24, t=48, b=44),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            bordercolor="rgba(0,0,0,0)",
            font=dict(color=PALETTE["text"], size=11),
        ),
        xaxis=dict(
            gridcolor=PALETTE["border"],
            zerolinecolor=PALETTE["border"],
            tickfont=dict(color=PALETTE["muted"]),
        ),
        yaxis=dict(
            gridcolor=PALETTE["border"],
            zerolinecolor=PALETTE["border"],
            tickfont=dict(color=PALETTE["muted"]),
        ),
    )
    return fig

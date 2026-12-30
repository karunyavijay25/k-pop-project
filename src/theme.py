"""UI theme, custom CSS, music-specific components, and Plotly styling."""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

PALETTE = {
    "bg": "#0B0B12",
    "sidebar": "#11111B",
    "card": "#191925",
    "card_hover": "#202030",
    "border": "#262638",
    "primary": "#A78BFA",
    "secondary": "#22D3EE",
    "accent": "#F472B6",
    "highlight": "#F472B6",
    "text": "#F8FAFC",
    "muted": "#A1A1B5",
}

CHART_COLORS = ["#A78BFA", "#22D3EE", "#F472B6", "#34D399", "#FBBF24", "#818CF8"]


def inject_custom_css() -> None:
    """Inject premium dark editorial CSS into Streamlit."""
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Manrope:wght@600;700;800&display=swap');

        html, body, [class*="css"] {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            background-color: {PALETTE['bg']};
            color: {PALETTE['text']};
        }}

        h1, h2, h3, .brand-title {{
            font-family: 'Manrope', 'Inter', sans-serif;
            letter-spacing: -0.02em;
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
            max-width: 1440px;
        }}

        .brand-box {{
            display: flex;
            align-items: center;
            gap: 0.7rem;
            padding: 0.35rem 0 0.9rem 0;
            border-bottom: 1px solid {PALETTE['border']};
            margin-bottom: 0.9rem;
        }}

        .brand-mark {{
            width: 34px;
            height: 34px;
            border-radius: 9px;
            background: linear-gradient(135deg, {PALETTE['primary']}, {PALETTE['secondary']});
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 800;
            font-size: 0.95rem;
            color: #09090F;
            flex-shrink: 0;
        }}

        .brand-title {{
            font-size: 1.05rem;
            font-weight: 800;
            color: {PALETTE['text']};
            line-height: 1.15;
        }}

        .brand-sub {{
            font-size: 0.72rem;
            color: {PALETTE['muted']};
        }}

        /* Sidebar radio navigation styling */
        section[data-testid="stSidebar"] div[role="radiogroup"] > label {{
            background-color: transparent;
            border: 1px solid transparent;
            border-radius: 8px;
            padding: 0.42rem 0.65rem;
            margin-bottom: 0.2rem;
            transition: all 0.15s ease;
        }}

        section[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {{
            background-color: {PALETTE['card']};
            border-color: {PALETTE['border']};
        }}

        .kpi-card {{
            background-color: {PALETTE['card']};
            border: 1px solid {PALETTE['border']};
            border-radius: 12px;
            padding: 1.1rem 1.25rem;
            transition: border-color 0.2s ease, transform 0.15s ease, background-color 0.2s ease;
            height: 100%;
        }}

        .kpi-card:hover {{
            border-color: {PALETTE['primary']};
            background-color: {PALETTE['card_hover']};
            transform: translateY(-2px);
        }}

        .kpi-label {{
            font-size: 0.72rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.07em;
            color: {PALETTE['muted']};
            margin-bottom: 0.35rem;
        }}

        .kpi-value {{
            font-family: 'Manrope', 'Inter', sans-serif;
            font-size: 1.65rem;
            font-weight: 700;
            color: {PALETTE['text']};
            line-height: 1.2;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }}

        .kpi-sub {{
            font-size: 0.78rem;
            color: {PALETTE['secondary']};
            margin-top: 0.3rem;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }}

        .song-card {{
            display: flex;
            align-items: center;
            gap: 0.85rem;
            background-color: {PALETTE['card']};
            border: 1px solid {PALETTE['border']};
            border-radius: 10px;
            padding: 0.65rem 0.85rem;
            margin-bottom: 0.55rem;
            transition: border-color 0.15s ease, background-color 0.15s ease;
        }}

        .song-card:hover {{
            border-color: {PALETTE['primary']};
            background-color: {PALETTE['card_hover']};
        }}

        .song-cover {{
            width: 46px;
            height: 46px;
            border-radius: 6px;
            object-fit: cover;
            background-color: {PALETTE['border']};
            flex-shrink: 0;
        }}

        .song-meta {{
            flex: 1;
            min-width: 0;
        }}

        .song-title {{
            font-size: 0.9rem;
            font-weight: 600;
            color: {PALETTE['text']};
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }}

        .song-artist {{
            font-size: 0.78rem;
            color: {PALETTE['muted']};
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }}

        .song-badge {{
            font-size: 0.75rem;
            font-weight: 600;
            color: {PALETTE['primary']};
            background-color: rgba(167, 139, 250, 0.12);
            border: 1px solid rgba(167, 139, 250, 0.25);
            border-radius: 6px;
            padding: 0.22rem 0.5rem;
            white-space: nowrap;
        }}

        .section-header {{
            font-family: 'Manrope', 'Inter', sans-serif;
            font-size: 1.08rem;
            font-weight: 700;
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

        /* Dark theme overrides for Streamlit inputs & tables */
        div[data-testid="stDataFrame"] {{
            background-color: #191925;
            border: 1px solid #262638;
            border-radius: 10px;
        }}

        .stTextInput input, .stSelectbox div[data-baseweb="select"] > div,
        .stMultiSelect div[data-baseweb="select"] > div,
        .stDateInput input {{
            background-color: #191925 !important;
            color: #F8FAFC !important;
            border-color: #262638 !important;
        }}

        #MainMenu {{visibility: hidden;}}
        footer {{visibility: hidden;}}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_brand_logo() -> None:
    """Render K-MOMENTUM editorial brand header in sidebar."""
    st.markdown(
        """
        <div class="brand-box">
            <div class="brand-mark">KM</div>
            <div>
                <div class="brand-title">K-MOMENTUM</div>
                <div class="brand-sub">South Korea Top 50 Intelligence</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_page_header(title: str, subtitle: str) -> None:
    """Render a consistent page title and description."""
    st.markdown(
        f"""
        <div style="margin-bottom: 1.1rem;">
            <h2 style="margin: 0 0 0.25rem 0; color: {PALETTE['text']}; font-size: 1.65rem; font-weight: 800;">{title}</h2>
            <p style="margin: 0; color: {PALETTE['muted']}; font-size: 0.92rem;">{subtitle}</p>
        </div>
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


def render_song_card(cover_url: str, song: str, artist: str, badge: str) -> None:
    """Render a music-specific song card with album artwork."""
    img_tag = (
        f'<img class="song-cover" src="{cover_url}" alt="cover" />'
        if cover_url
        else '<div class="song-cover"></div>'
    )
    st.markdown(
        f"""
        <div class="song-card">
            {img_tag}
            <div class="song-meta">
                <div class="song-title">{song}</div>
                <div class="song-artist">{artist}</div>
            </div>
            <div class="song-badge">{badge}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def style_plotly_fig(fig: go.Figure, title: str = "", height: int = 400) -> go.Figure:
    """Apply consistent dark editorial styling to any Plotly figure."""
    fig.update_layout(
        title=dict(text=title, font=dict(size=15, color=PALETTE["text"], family="Manrope, Inter")),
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

"""Enterprise SaaS design system, reusable UI components, and Plotly styling."""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

PALETTE = {
    "bg": "#0B0C12",
    "sidebar": "#12131C",
    "card": "#191B27",
    "card_hover": "#1F2230",
    "border": "#292B39",
    "primary": "#A78BFA",
    "secondary": "#22D3EE",
    "accent": "#F472B6",
    "highlight": "#F472B6",
    "text": "#F5F5FA",
    "muted": "#9295A7",
}

CHART_COLORS = ["#A78BFA", "#22D3EE", "#F472B6", "#34D399", "#FBBF24", "#818CF8"]

CHART_HEIGHT_GRID = 360
CHART_HEIGHT_FULL = 420


def inject_custom_css() -> None:
    """Inject enterprise dark SaaS CSS using an 8px spacing system."""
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

        /* Fixed-width 250px sidebar */
        section[data-testid="stSidebar"] {{
            background-color: {PALETTE['sidebar']};
            border-right: 1px solid {PALETTE['border']};
            min-width: 250px !important;
            max-width: 250px !important;
        }}

        .block-container {{
            padding: 24px 32px 40px 32px;
            max-width: 1360px;
        }}

        .brand-box {{
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 4px 0 16px 0;
            border-bottom: 1px solid {PALETTE['border']};
            margin-bottom: 16px;
        }}

        .brand-mark {{
            width: 32px;
            height: 32px;
            border-radius: 8px;
            background-color: {PALETTE['primary']};
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 700;
            font-size: 0.85rem;
            color: {PALETTE['bg']};
            flex-shrink: 0;
        }}

        .brand-title {{
            font-size: 0.92rem;
            font-weight: 700;
            color: {PALETTE['text']};
            letter-spacing: 0.02em;
            line-height: 1.2;
        }}

        .brand-sub {{
            font-size: 0.72rem;
            color: {PALETTE['muted']};
        }}

        /* Sidebar radio navigation */
        section[data-testid="stSidebar"] div[role="radiogroup"] > label {{
            background-color: transparent;
            border: 1px solid transparent;
            border-radius: 8px;
            padding: 8px 12px;
            margin-bottom: 4px;
            font-size: 0.86rem;
            transition: background-color 0.15s ease, border-color 0.15s ease;
        }}

        section[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {{
            background-color: {PALETTE['card']};
            border-color: {PALETTE['border']};
        }}

        /* Equal-height KPI cards */
        .kpi-card {{
            background-color: {PALETTE['card']};
            border: 1px solid {PALETTE['border']};
            border-radius: 10px;
            padding: 16px 20px;
            min-height: 112px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            transition: border-color 0.15s ease, background-color 0.15s ease;
        }}

        .kpi-card:hover {{
            border-color: {PALETTE['primary']};
            background-color: {PALETTE['card_hover']};
        }}

        .kpi-label {{
            font-size: 0.72rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: {PALETTE['muted']};
            margin-bottom: 8px;
        }}

        .kpi-value {{
            font-size: 1.5rem;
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
            margin-top: 8px;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }}

        /* Music song cards */
        .song-card {{
            display: flex;
            align-items: center;
            gap: 12px;
            background-color: {PALETTE['card']};
            border: 1px solid {PALETTE['border']};
            border-radius: 10px;
            padding: 12px 14px;
            margin-bottom: 8px;
            transition: border-color 0.15s ease, background-color 0.15s ease;
        }}

        .song-card:hover {{
            border-color: {PALETTE['primary']};
            background-color: {PALETTE['card_hover']};
        }}

        .song-cover {{
            width: 44px;
            height: 44px;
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
            font-size: 0.88rem;
            font-weight: 600;
            color: {PALETTE['text']};
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }}

        .song-artist {{
            font-size: 0.76rem;
            color: {PALETTE['muted']};
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }}

        .song-badge {{
            font-size: 0.74rem;
            font-weight: 600;
            color: {PALETTE['primary']};
            background-color: rgba(167, 139, 250, 0.12);
            border: 1px solid rgba(167, 139, 250, 0.25);
            border-radius: 6px;
            padding: 4px 8px;
            white-space: nowrap;
        }}

        .section-wrap {{
            margin: 24px 0 12px 0;
            padding-bottom: 8px;
            border-bottom: 1px solid {PALETTE['border']};
        }}

        .section-title {{
            font-size: 1.02rem;
            font-weight: 600;
            color: {PALETTE['text']};
            margin: 0;
        }}

        .section-desc {{
            font-size: 0.82rem;
            color: {PALETTE['muted']};
            margin: 2px 0 0 0;
        }}

        .insight-box {{
            background-color: {PALETTE['card']};
            border: 1px solid {PALETTE['border']};
            border-left: 3px solid {PALETTE['primary']};
            border-radius: 8px;
            padding: 12px 16px;
            margin-bottom: 8px;
            color: {PALETTE['text']};
            font-size: 0.88rem;
            line-height: 1.5;
        }}

        .disclaimer-box {{
            background-color: rgba(167, 139, 250, 0.08);
            border: 1px solid rgba(167, 139, 250, 0.25);
            border-radius: 8px;
            padding: 12px 16px;
            color: {PALETTE['muted']};
            font-size: 0.84rem;
            margin-bottom: 16px;
        }}

        /* Dark theme overrides for Streamlit inputs & tables */
        div[data-testid="stDataFrame"] {{
            background-color: {PALETTE['card']};
            border: 1px solid {PALETTE['border']};
            border-radius: 10px;
        }}

        .stTextInput input, .stSelectbox div[data-baseweb="select"] > div,
        .stMultiSelect div[data-baseweb="select"] > div,
        .stDateInput input {{
            background-color: {PALETTE['card']} !important;
            color: {PALETTE['text']} !important;
            border-color: {PALETTE['border']} !important;
        }}

        #MainMenu {{visibility: hidden;}}
        footer {{visibility: hidden;}}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_brand_logo() -> None:
    """Render K-MOMENTUM INTELLIGENCE brand header in sidebar."""
    st.markdown(
        """
        <div class="brand-box">
            <div class="brand-mark">KM</div>
            <div>
                <div class="brand-title">K-MOMENTUM</div>
                <div class="brand-sub">INTELLIGENCE</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_page_header(title: str, subtitle: str) -> None:
    """Render a restrained, aligned page title and subtitle."""
    st.markdown(
        f"""
        <div style="margin-bottom: 24px;">
            <h1 style="margin: 0 0 4px 0; color: {PALETTE['text']}; font-size: 1.55rem; font-weight: 700; letter-spacing: -0.02em;">{title}</h1>
            <p style="margin: 0; color: {PALETTE['muted']}; font-size: 0.9rem;">{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_section_header(title: str, description: str = "") -> None:
    """Render a consistent section heading with optional short description."""
    desc_html = f'<p class="section-desc">{description}</p>' if description else ""
    st.markdown(
        f"""
        <div class="section-wrap">
            <div class="section-title">{title}</div>
            {desc_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(label: str, value: str, sub: str = "") -> None:
    """Render an equal-height KPI card."""
    sub_html = f'<div class="kpi-sub">{sub}</div>' if sub else ""
    st.markdown(
        f"""
        <div class="kpi-card">
            <div>
                <div class="kpi-label">{label}</div>
                <div class="kpi-value">{value}</div>
            </div>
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


def style_plotly_fig(fig: go.Figure, title: str = "", height: int = CHART_HEIGHT_GRID) -> go.Figure:
    """Apply consistent dark enterprise styling to any Plotly figure."""
    fig.update_layout(
        title=dict(text=title, font=dict(size=14, color=PALETTE["text"], family="Inter")),
        paper_bgcolor=PALETTE["card"],
        plot_bgcolor=PALETTE["card"],
        font=dict(color=PALETTE["muted"], family="Inter", size=12),
        height=height,
        margin=dict(l=48, r=24, t=48, b=40),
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

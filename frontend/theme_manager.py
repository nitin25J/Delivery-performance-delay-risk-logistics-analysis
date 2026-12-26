"""Centralized Light / Dark theme management for the Streamlit dashboard.

Provides a single source of truth for:
- Persistent theme state (``st.session_state``) across all five pages
- Premium enterprise Light Mode palette and preserved Dark Mode palette
- Shared sidebar branding and theme switcher control
- High-specificity CSS using stable ``data-testid`` / BaseWeb selectors
- Minimal inline SVG icon helpers (zero external assets)
- Theme-aware Plotly layout and heatmap colorscales
- Theme-aware Pandas Styler formatting for ``st.dataframe``
"""

from __future__ import annotations

from typing import Any

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

LIGHT_MODE = "Light Mode"
DARK_MODE = "Dark Mode"
THEME_OPTIONS: tuple[str, str] = (LIGHT_MODE, DARK_MODE)
DEFAULT_THEME = LIGHT_MODE

THEME_STATE_KEY = "dash_theme_mode"
THEME_WIDGET_KEY = "_widget_dash_theme_mode"

# Lightweight stroke SVG icons (16x16 viewBox, inherit currentColor)
ICON_SVGS: dict[str, str] = {
    "package": (
        '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" '
        'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M16.5 9.4 7.55 4.24"/><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4'
        'A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/>'
        '<path d="M3.27 6.96 12 12.01l8.73-5.05"/><path d="M12 22.08V12"/></svg>'
    ),
    "check": (
        '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" '
        'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><path d="m9 11 3 3L22 4"/></svg>'
    ),
    "clock": (
        '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" '
        'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/></svg>'
    ),
    "alert": (
        '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" '
        'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/>'
        '<path d="M12 9v4"/><path d="M12 17h.01"/></svg>'
    ),
    "gauge": (
        '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" '
        'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="m12 14 4-4"/><path d="M3.34 19a10 10 0 1 1 17.32 0"/></svg>'
    ),
    "globe": (
        '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" '
        'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="12" cy="12" r="10"/><path d="M2 12h20"/>'
        '<path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 '
        '15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>'
    ),
    "ban": (
        '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" '
        'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="12" cy="12" r="10"/><path d="m4.9 4.9 14.2 14.2"/></svg>'
    ),
    "info": (
        '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" '
        'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/></svg>'
    ),
    "chart": (
        '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" '
        'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M3 3v18h18"/><path d="M18 17V9"/><path d="M13 17V5"/><path d="M8 17v-3"/></svg>'
    ),
    "layers": (
        '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" '
        'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="m12.83 2.18a2 2 0 0 0-1.66 0L2.6 6.08a1 1 0 0 0 0 1.83l8.58 3.91'
        'a2 2 0 0 0 1.66 0l8.58-3.9a1 1 0 0 0 0-1.83Z"/>'
        '<path d="m22 17.65-9.17 4.16a2 2 0 0 1-1.66 0L2 17.65"/>'
        '<path d="m22 12.65-9.17 4.16a2 2 0 0 1-1.66 0L2 12.65"/></svg>'
    ),
    "users": (
        '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" '
        'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/>'
        '<circle cx="9" cy="7" r="4"/>'
        '<path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>'
    ),
    "truck": (
        '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" '
        'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M14 18V6a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2v11a1 1 0 0 0 1 1h2"/>'
        '<path d="M15 18H9"/><path d="M19 18h2a1 1 0 0 0 1-1v-3.65a1 1 0 0 0-.22-.624'
        'l-3.48-4.35A1 1 0 0 0 17.52 8H14"/>'
        '<circle cx="17" cy="18" r="2"/><circle cx="7" cy="18" r="2"/></svg>'
    ),
}

# Premium Enterprise Light Mode color system
LIGHT_PALETTE: dict[str, str] = {
    "mode": LIGHT_MODE,
    "color_scheme": "light",
    # Brand & accents
    "navy": "#102B5C",
    "navy_soft": "#1B3F78",
    "blue": "#2563EB",
    "sky": "#3B82F6",
    "accent": "#2563EB",
    "accent_secondary": "#1B3F78",
    "accent_hover": "#1D4ED8",
    # Semantic / chart series
    "early": "#0284C7",
    "on_time": "#059669",
    "delayed": "#DC2626",
    "canceled": "#6D629B",
    "actual": "#D97706",
    "scheduled": "#2563EB",
    "neutral": "#94A3B8",
    "success": "#059669",
    "warning": "#D97706",
    "error": "#DC2626",
    # Surfaces
    "bg_page": "#F6F9FF",
    "bg_sidebar": "#F0F5FC",
    "bg_header": "#F6F9FF",
    "bg_card": "#FFFFFF",
    "bg_elevated": "#FFFFFF",
    "bg_input": "#FFFFFF",
    "bg_popover": "#FFFFFF",
    "bg_hover": "#E2ECFA",
    "bg_hover_soft": "#EDF3FC",
    # Hero banner (deep navy -> blue gradient with crisp pure-white text)
    "banner_start": "#102B5C",
    "banner_end": "#1B3F78",
    "banner_accent": "#2563EB",
    "banner_border": "#1B3F78",
    "banner_text": "#FFFFFF",
    "banner_sub": "#E6EEF9",
    "banner_badge_bg": "rgba(255, 255, 255, 0.14)",
    "banner_badge_border": "rgba(255, 255, 255, 0.28)",
    "banner_badge_text": "#F8FAFF",
    "shadow_banner": "0 8px 24px rgba(16, 43, 92, 0.16)",
    "shadow_card": "0 2px 10px rgba(16, 43, 92, 0.05)",
    "shadow_card_hover": "0 6px 18px rgba(16, 43, 92, 0.10)",
    # Text
    "heading": "#102B5C",
    "text_primary": "#172B4D",
    "text_secondary": "#334A6B",
    "text_muted": "#52647D",
    "placeholder": "#6B7C93",
    # Borders
    "border": "#DCE5F1",
    "border_strong": "#C3D2E6",
    # Multiselect tags (light blue bg, deep navy text — high contrast)
    "tag_bg": "#DBEAFE",
    "tag_hover_bg": "#BFDBFE",
    "tag_text": "#102B5C",
    "tag_border": "#93C5FD",
    "tag_close": "#102B5C",
    "tag_close_hover_bg": "#93C5FD",
    # Buttons
    "btn_bg": "#FFFFFF",
    "btn_text": "#102B5C",
    "btn_border": "#C3D2E6",
    "btn_hover_bg": "#DBEAFE",
    "btn_hover_border": "#2563EB",
    "btn_hover_text": "#102B5C",
    "btn_disabled_bg": "#EEF3FA",
    "btn_disabled_text": "#8B9BB2",
    # Theme switcher
    "switch_bg": "#E2ECFA",
    "switch_border": "#C3D2E6",
    "switch_active_bg": "#102B5C",
    "switch_active_text": "#FFFFFF",
    "switch_inactive_text": "#334A6B",
    # Callouts & inline code
    "note_bg": "#EFF6FF",
    "note_border": "#2563EB",
    "note_text": "#172B4D",
    "warn_bg": "#FFFBEB",
    "warn_border": "#D97706",
    "warn_text": "#78350F",
    "info_bg": "#EFF6FF",
    "info_border": "#2563EB",
    "info_text": "#102B5C",
    "error_bg": "#FEF2F2",
    "error_border": "#DC2626",
    "error_text": "#7F1D1D",
    "code_bg": "#E8F0FC",
    "code_text": "#102B5C",
    "code_border": "#C9DAEF",
    # Tables (white surface, navy header, subtle alternating rows)
    "table_header_bg": "#102B5C",
    "table_header_text": "#FFFFFF",
    "table_row_bg": "#FFFFFF",
    "table_row_alt_bg": "#F6F9FF",
    "table_text": "#172B4D",
    "table_border": "#DCE5F1",
    # Plotly
    "plotly_template": "plotly_white",
    "chart_paper_bg": "#FFFFFF",
    "chart_plot_bg": "#FFFFFF",
    "chart_grid": "#E6EEF7",
    "chart_axis": "#C3D2E6",
    "chart_text": "#172B4D",
    "chart_muted": "#52647D",
    "chart_title": "#102B5C",
    "chart_hover_bg": "#FFFFFF",
    "chart_hover_text": "#172B4D",
    "chart_hover_border": "#C3D2E6",
    "chart_ref_line": "#102B5C",
    "chart_annotation_bg": "rgba(246, 249, 255, 0.94)",
    "chart_annotation_border": "#C3D2E6",
    "heatmap_text_color": "#102B5C",
    # Scrollbar
    "scrollbar_track": "#F0F5FC",
    "scrollbar_thumb": "#C3D2E6",
}

# Existing Dark Mode palette — intentionally preserved unchanged
DARK_PALETTE: dict[str, str] = {
    "mode": DARK_MODE,
    "color_scheme": "dark",
    # Brand & accents (blue/cyan tuned for dark slate, no neon glare)
    "navy": "#38BDF8",
    "navy_soft": "#1E3A5F",
    "blue": "#60A5FA",
    "sky": "#38BDF8",
    "accent": "#38BDF8",
    "accent_secondary": "#60A5FA",
    "accent_hover": "#7DD3FC",
    # Semantic / chart series (distinguishable on dark surfaces)
    "early": "#38BDF8",
    "on_time": "#34D399",
    "delayed": "#F87171",
    "canceled": "#94A3B8",
    "actual": "#FBBF24",
    "scheduled": "#60A5FA",
    "neutral": "#64748B",
    "success": "#34D399",
    "warning": "#FBBF24",
    "error": "#F87171",
    # Surfaces (deep charcoal-navy, elevated slate cards — never pure black)
    "bg_page": "#0F172A",
    "bg_sidebar": "#162033",
    "bg_header": "#0F172A",
    "bg_card": "#1E293B",
    "bg_elevated": "#243247",
    "bg_input": "#111C30",
    "bg_popover": "#1B2840",
    "bg_hover": "#2A3B54",
    "bg_hover_soft": "#243247",
    # Banner
    "banner_start": "#1E3A5F",
    "banner_end": "#172554",
    "banner_accent": "#1E3A5F",
    "banner_border": "#334155",
    "banner_text": "#F8FAFC",
    "banner_sub": "#CBD5E1",
    "banner_badge_bg": "rgba(56, 189, 248, 0.14)",
    "banner_badge_border": "rgba(56, 189, 248, 0.30)",
    "banner_badge_text": "#E0F2FE",
    "shadow_banner": "0 4px 16px rgba(2, 6, 23, 0.45)",
    "shadow_card": "0 2px 6px rgba(2, 6, 23, 0.35)",
    "shadow_card_hover": "0 4px 12px rgba(2, 6, 23, 0.48)",
    # Text
    "heading": "#F1F5F9",
    "text_primary": "#E2E8F0",
    "text_secondary": "#CBD5E1",
    "text_muted": "#94A3B8",
    "placeholder": "#7C8FA6",
    # Borders
    "border": "#334155",
    "border_strong": "#475569",
    # Multiselect tags (dark blue with crisp light text, zero bright red)
    "tag_bg": "#1E3A5F",
    "tag_hover_bg": "#264B7A",
    "tag_text": "#E0F2FE",
    "tag_border": "#3B82F6",
    "tag_close": "#BAE6FD",
    "tag_close_hover_bg": "#2B4F81",
    # Buttons
    "btn_bg": "#1E293B",
    "btn_text": "#E2E8F0",
    "btn_border": "#475569",
    "btn_hover_bg": "#2A3B54",
    "btn_hover_border": "#38BDF8",
    "btn_hover_text": "#F8FAFC",
    "btn_disabled_bg": "#162033",
    "btn_disabled_text": "#64748B",
    # Theme switcher
    "switch_bg": "#0F172A",
    "switch_border": "#334155",
    "switch_active_bg": "#2563EB",
    "switch_active_text": "#FFFFFF",
    "switch_inactive_text": "#CBD5E1",
    # Callouts & inline code
    "note_bg": "#172554",
    "note_border": "#38BDF8",
    "note_text": "#E2E8F0",
    "warn_bg": "#2E2212",
    "warn_border": "#F59E0B",
    "warn_text": "#FDE68A",
    "info_bg": "#172554",
    "info_border": "#38BDF8",
    "info_text": "#E0F2FE",
    "error_bg": "#3B181C",
    "error_border": "#F87171",
    "error_text": "#FECACA",
    "code_bg": "#0F172A",
    "code_text": "#7DD3FC",
    "code_border": "#334155",
    # Tables
    "table_header_bg": "#243247",
    "table_header_text": "#F1F5F9",
    "table_row_bg": "#1E293B",
    "table_row_alt_bg": "#172133",
    "table_text": "#E2E8F0",
    "table_border": "#334155",
    # Plotly
    "plotly_template": "plotly_dark",
    "chart_paper_bg": "#1E293B",
    "chart_plot_bg": "#1E293B",
    "chart_grid": "#334155",
    "chart_axis": "#475569",
    "chart_text": "#E2E8F0",
    "chart_muted": "#94A3B8",
    "chart_title": "#F1F5F9",
    "chart_hover_bg": "#0F172A",
    "chart_hover_text": "#F8FAFC",
    "chart_hover_border": "#475569",
    "chart_ref_line": "#38BDF8",
    "chart_annotation_bg": "rgba(15, 23, 42, 0.90)",
    "chart_annotation_border": "#475569",
    "heatmap_text_color": "#F8FAFC",
    # Scrollbar
    "scrollbar_track": "#162033",
    "scrollbar_thumb": "#475569",
}

PALETTES: dict[str, dict[str, str]] = {
    LIGHT_MODE: LIGHT_PALETTE,
    DARK_MODE: DARK_PALETTE,
}


def get_icon_svg(name: str) -> str:
    """Return a lightweight inline SVG string for a named icon, or empty string."""
    return ICON_SVGS.get(name, "")


def init_theme_state() -> str:
    """Initialize and normalize persistent theme mode in ``st.session_state``."""
    current = st.session_state.get(THEME_STATE_KEY)
    if current not in PALETTES:
        st.session_state[THEME_STATE_KEY] = DEFAULT_THEME
    return str(st.session_state[THEME_STATE_KEY])


def get_current_theme() -> str:
    """Return the active theme name (``"Light Mode"`` or ``"Dark Mode"``)."""
    return init_theme_state()


def set_theme(theme: str) -> str:
    """Set the active theme mode after validation (never alters filter state)."""
    resolved = theme if theme in PALETTES else DEFAULT_THEME
    st.session_state[THEME_STATE_KEY] = resolved
    return resolved


def is_dark_mode(theme: str | None = None) -> bool:
    """Return ``True`` when Dark Mode is active."""
    active = theme if theme in PALETTES else get_current_theme()
    return active == DARK_MODE


def get_theme_palette(theme: str | None = None) -> dict[str, str]:
    """Return a copy of the active theme palette dictionary."""
    active = theme if theme in PALETTES else get_current_theme()
    return dict(PALETTES[active])


def _sync_theme_widget() -> None:
    """Sync segmented-control / radio widget state back to canonical session key.

    Guards against ``None`` if a user clicks an already-selected segmented button.
    """
    picked = st.session_state.get(THEME_WIDGET_KEY)
    if picked in PALETTES:
        st.session_state[THEME_STATE_KEY] = picked
    else:
        st.session_state[THEME_WIDGET_KEY] = get_current_theme()


def render_sidebar_theme_switcher() -> str:
    """Render branded sidebar header and persistent Light / Dark Mode switcher."""
    current = init_theme_state()
    st.session_state[THEME_WIDGET_KEY] = current
    brand_svg = get_icon_svg("truck")

    with st.sidebar:
        st.markdown(
            f"""
            <div class="sidebar-brand">
                <div class="sidebar-brand-icon">{brand_svg}</div>
                <div class="sidebar-brand-text">
                    <div class="sidebar-brand-title">Logistics Analytics</div>
                    <div class="sidebar-brand-sub">Global Supply Chain Operations</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if hasattr(st, "segmented_control"):
            chosen = st.segmented_control(
                "Appearance",
                options=list(THEME_OPTIONS),
                key=THEME_WIDGET_KEY,
                on_change=_sync_theme_widget,
                selection_mode="single",
                width="stretch",
                help="Switch between Light Mode and Dark Mode without resetting filters.",
            )
            if chosen in PALETTES:
                st.session_state[THEME_STATE_KEY] = chosen
        else:
            chosen = st.radio(
                "Appearance",
                options=list(THEME_OPTIONS),
                key=THEME_WIDGET_KEY,
                on_change=_sync_theme_widget,
                horizontal=True,
                help="Switch between Light Mode and Dark Mode without resetting filters.",
            )
            if chosen in PALETTES:
                st.session_state[THEME_STATE_KEY] = chosen
        st.markdown("---")

    return get_current_theme()


def build_theme_css(theme: str | None = None) -> str:
    """Generate complete theme CSS using stable ``data-testid`` / BaseWeb selectors.

    Specificity is ordered intentionally so global typography rules never
    override hero-banner text or selected multiselect chip colors.
    """
    p = get_theme_palette(theme)
    dark = is_dark_mode(theme)
    focus_ring = "rgba(56, 189, 248, 0.25)" if dark else "rgba(37, 99, 235, 0.20)"
    popover_shadow = (
        "0 12px 28px rgba(2, 6, 23, 0.55)"
        if dark
        else "0 12px 28px rgba(16, 43, 92, 0.14)"
    )
    return f"""
        <style>
            :root {{
                color-scheme: {p["color_scheme"]};
                --dash-bg-page: {p["bg_page"]};
                --dash-bg-sidebar: {p["bg_sidebar"]};
                --dash-bg-card: {p["bg_card"]};
                --dash-bg-input: {p["bg_input"]};
                --dash-text: {p["text_primary"]};
                --dash-muted: {p["text_muted"]};
                --dash-border: {p["border"]};
                --dash-accent: {p["accent"]};
                --dash-navy: {p["navy"]};
            }}

            /* === Global App Surfaces === */
            html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {{
                background-color: {p["bg_page"]} !important;
                color: {p["text_primary"]} !important;
                color-scheme: {p["color_scheme"]};
            }}

            header[data-testid="stHeader"],
            [data-testid="stToolbar"],
            [data-testid="stDecoration"] {{
                background-color: {p["bg_header"]} !important;
                color: {p["text_primary"]} !important;
            }}
            header[data-testid="stHeader"] button,
            header[data-testid="stHeader"] a,
            header[data-testid="stHeader"] svg,
            [data-testid="stToolbar"] button,
            [data-testid="stToolbar"] svg {{
                color: {p["text_secondary"]} !important;
                fill: {p["text_secondary"]} !important;
            }}
            header[data-testid="stHeader"] button:hover {{
                background-color: {p["bg_hover_soft"]} !important;
            }}

            .block-container {{
                padding-top: 1.35rem;
                padding-bottom: 2.5rem;
                max-width: 1440px;
            }}

            /* === Base Typography (scoped away from hero banner, tags & buttons) === */
            .stApp [data-testid="stMarkdownContainer"] h1:not(.hero-title),
            .stApp [data-testid="stMarkdownContainer"] h2,
            .stApp [data-testid="stMarkdownContainer"] h3,
            .stApp [data-testid="stMarkdownContainer"] h4,
            .stApp [data-testid="stMarkdownContainer"] h5,
            .stApp [data-testid="stMarkdownContainer"] h6 {{
                color: {p["heading"]};
            }}
            .stApp [data-testid="stMarkdownContainer"] p,
            .stApp [data-testid="stMarkdownContainer"] li {{
                color: {p["text_primary"]};
            }}
            .stApp [data-testid="stCaptionContainer"],
            .stApp [data-testid="stCaptionContainer"] p,
            .stApp [data-testid="stCaptionContainer"] span,
            .stApp [data-testid="stCaptionContainer"] strong {{
                color: {p["text_muted"]} !important;
            }}
            .stApp hr {{
                border-color: {p["border"]} !important;
                background-color: {p["border"]} !important;
                opacity: 1 !important;
            }}
            .stApp code {{
                background-color: {p["code_bg"]} !important;
                color: {p["code_text"]} !important;
                border: 1px solid {p["code_border"]} !important;
                border-radius: 5px;
                padding: 0.08rem 0.36rem;
                font-size: 0.84em;
                font-weight: 500;
            }}

            /* === Hero Banner Header (ultra-high specificity to guarantee pure white title) === */
            .stApp div.dash-header,
            div.dash-header {{
                background: linear-gradient(125deg, {p["banner_start"]} 0%, {p["banner_end"]} 62%, {p["banner_accent"]} 100%) !important;
                color: {p["banner_text"]} !important;
                border: 1px solid {p["banner_border"]} !important;
                padding: 1.4rem 1.75rem !important;
                border-radius: 14px !important;
                margin-bottom: 1rem !important;
                box-shadow: {p["shadow_banner"]} !important;
                position: relative;
                overflow: hidden;
            }}
            .stApp div.dash-header .hero-eyebrow {{
                display: inline-flex;
                align-items: center;
                gap: 0.4rem;
                font-size: 0.71rem;
                font-weight: 700;
                letter-spacing: 0.09em;
                text-transform: uppercase;
                background: {p["banner_badge_bg"]};
                border: 1px solid {p["banner_badge_border"]};
                color: {p["banner_badge_text"]} !important;
                padding: 0.22rem 0.65rem;
                border-radius: 999px;
                margin-bottom: 0.6rem;
            }}
            .stApp div.dash-header .hero-eyebrow svg {{
                width: 13px;
                height: 13px;
                stroke: {p["banner_badge_text"]} !important;
            }}
            .stApp div.dash-header h1,
            .stApp div.dash-header h1.hero-title,
            .stApp [data-testid="stMarkdownContainer"] div.dash-header h1,
            .stApp [data-testid="stMarkdownContainer"] div.dash-header h1 * {{
                font-size: 1.58rem !important;
                font-weight: 700 !important;
                letter-spacing: -0.015em !important;
                margin: 0 0 0.32rem 0 !important;
                padding: 0 !important;
                color: {p["banner_text"]} !important;
                -webkit-text-fill-color: {p["banner_text"]} !important;
                line-height: 1.24 !important;
            }}
            .stApp div.dash-header p,
            .stApp div.dash-header p.hero-subtitle,
            .stApp [data-testid="stMarkdownContainer"] div.dash-header p,
            .stApp [data-testid="stMarkdownContainer"] div.dash-header p * {{
                margin: 0 !important;
                font-size: 0.92rem !important;
                font-weight: 400 !important;
                color: {p["banner_sub"]} !important;
                -webkit-text-fill-color: {p["banner_sub"]} !important;
                line-height: 1.4 !important;
            }}

            /* === Sidebar === */
            section[data-testid="stSidebar"],
            section[data-testid="stSidebar"] > div,
            section[data-testid="stSidebar"] [data-testid="stSidebarContent"],
            section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {{
                background-color: {p["bg_sidebar"]} !important;
                color: {p["text_primary"]} !important;
            }}
            section[data-testid="stSidebar"] {{
                border-right: 1px solid {p["border"]} !important;
            }}
            @media (min-width: 992px) {{
                section[data-testid="stSidebar"][aria-expanded="true"] {{
                    min-width: 270px !important;
                    max-width: 300px !important;
                }}
            }}
            section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h3 {{
                color: {p["heading"]} !important;
                font-size: 0.98rem !important;
                font-weight: 700 !important;
                margin-bottom: 0.15rem !important;
            }}
            section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
            section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] label {{
                color: {p["heading"]} !important;
                font-weight: 600 !important;
                font-size: 0.83rem !important;
            }}
            section[data-testid="stSidebar"] [data-testid="stMultiSelect"] {{
                margin-bottom: 0.35rem !important;
            }}
            section[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
            section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p,
            section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] strong {{
                color: {p["text_muted"]} !important;
                font-size: 0.78rem !important;
                line-height: 1.38 !important;
            }}
            section[data-testid="stSidebar"] [data-testid="stTooltipIcon"] svg {{
                color: {p["text_muted"]} !important;
                fill: {p["text_muted"]} !important;
            }}
            section[data-testid="stSidebar"] hr {{
                border-color: {p["border"]} !important;
                margin: 0.75rem 0 !important;
            }}

            /* Sidebar Brand Header */
            .sidebar-brand {{
                display: flex;
                align-items: center;
                gap: 0.65rem;
                padding: 0.25rem 0 0.75rem 0;
            }}
            .sidebar-brand-icon {{
                width: 34px;
                height: 34px;
                min-width: 34px;
                border-radius: 9px;
                background: linear-gradient(135deg, {p["banner_start"]} 0%, {p["banner_accent"]} 100%);
                color: #FFFFFF;
                display: flex;
                align-items: center;
                justify-content: center;
                box-shadow: 0 3px 8px rgba(16, 43, 92, 0.18);
            }}
            .sidebar-brand-icon svg {{
                width: 18px;
                height: 18px;
                stroke: #FFFFFF !important;
            }}
            .sidebar-brand-title {{
                font-size: 1rem;
                font-weight: 700;
                color: {p["heading"]};
                letter-spacing: -0.01em;
                line-height: 1.2;
            }}
            .sidebar-brand-sub {{
                font-size: 0.74rem;
                color: {p["text_muted"]};
                line-height: 1.25;
            }}

            /* Sidebar Multipage Nav + Subtle Icons */
            [data-testid="stSidebarNav"] {{
                background-color: {p["bg_sidebar"]} !important;
                border-bottom: 1px solid {p["border"]} !important;
                padding: 0.4rem 0 0.55rem 0 !important;
                margin-bottom: 0.3rem !important;
            }}
            [data-testid="stSidebarNav"] ul {{
                gap: 0.15rem !important;
            }}
            [data-testid="stSidebarNav"] a {{
                color: {p["text_secondary"]} !important;
                border-radius: 8px !important;
                margin: 0.1rem 0.45rem !important;
                padding: 0.42rem 0.65rem !important;
                border-left: 3px solid transparent !important;
                transition: background-color 0.15s ease, color 0.15s ease, border-color 0.15s ease;
            }}
            [data-testid="stSidebarNav"] a span {{
                color: {p["text_secondary"]} !important;
                font-size: 0.86rem !important;
            }}
            [data-testid="stSidebarNav"] a:hover {{
                background-color: {p["bg_hover"]} !important;
            }}
            [data-testid="stSidebarNav"] a:hover span {{
                color: {p["heading"]} !important;
            }}
            [data-testid="stSidebarNav"] a[aria-current="page"] {{
                background-color: {p["tag_bg"]} !important;
                border-left: 3px solid {p["accent"]} !important;
                box-shadow: 0 1px 3px rgba(16, 43, 92, 0.06);
            }}
            [data-testid="stSidebarNav"] a[aria-current="page"] span {{
                color: {p["tag_text"]} !important;
                font-weight: 600 !important;
            }}
            [data-testid="stSidebarNav"] a[href$="/app"]::before,
            [data-testid="stSidebarNav"] li:first-child a::before {{
                content: "🏠";
                margin-right: 0.45rem;
                font-size: 0.85rem;
            }}
            [data-testid="stSidebarNav"] a[href*="Delivery_Overview"]::before {{
                content: "🚚";
                margin-right: 0.45rem;
                font-size: 0.85rem;
            }}
            [data-testid="stSidebarNav"] a[href*="Delay_Risk"]::before {{
                content: "⚠️";
                margin-right: 0.45rem;
                font-size: 0.85rem;
            }}
            [data-testid="stSidebarNav"] a[href*="Shipping_Mode"]::before {{
                content: "🚢";
                margin-right: 0.45rem;
                font-size: 0.85rem;
            }}
            [data-testid="stSidebarNav"] a[href*="Regional_Analysis"]::before {{
                content: "🌍";
                margin-right: 0.45rem;
                font-size: 0.85rem;
            }}
            [data-testid="stSidebarNav"] a[href*="Customer_Segment"]::before {{
                content: "👥";
                margin-right: 0.45rem;
                font-size: 0.85rem;
            }}
            [data-testid="stSidebarCollapseButton"] button,
            [data-testid="collapsedControl"] button {{
                color: {p["text_secondary"]} !important;
                background-color: transparent !important;
            }}

            /* === Theme Switcher (Segmented Control) === */
            [data-testid="stSegmentedControl"] [data-baseweb="button-group"] {{
                background-color: {p["switch_bg"]} !important;
                border: 1px solid {p["switch_border"]} !important;
                border-radius: 9px !important;
                padding: 3px !important;
                gap: 4px !important;
                width: 100% !important;
            }}
            [data-testid="stSegmentedControl"] button {{
                background-color: transparent !important;
                color: {p["switch_inactive_text"]} !important;
                border: none !important;
                border-radius: 6px !important;
                font-size: 0.82rem !important;
                font-weight: 600 !important;
                padding: 0.36rem 0.5rem !important;
                transition: background-color 0.15s ease, color 0.15s ease !important;
                box-shadow: none !important;
            }}
            [data-testid="stSegmentedControl"] button p,
            [data-testid="stSegmentedControl"] button span {{
                color: inherit !important;
                -webkit-text-fill-color: inherit !important;
            }}
            [data-testid="stSegmentedControl"] button:hover {{
                background-color: {p["bg_hover"]} !important;
                color: {p["heading"]} !important;
            }}
            [data-testid="stSegmentedControl"] button[aria-pressed="true"],
            [data-testid="stSegmentedControl"] button[kind="segmented_controlActive"] {{
                background-color: {p["switch_active_bg"]} !important;
                color: {p["switch_active_text"]} !important;
                box-shadow: 0 2px 5px rgba(16, 43, 92, 0.22) !important;
            }}
            [data-testid="stSegmentedControl"] button[aria-pressed="true"] p,
            [data-testid="stSegmentedControl"] button[aria-pressed="true"] span,
            [data-testid="stSegmentedControl"] button[kind="segmented_controlActive"] p,
            [data-testid="stSegmentedControl"] button[kind="segmented_controlActive"] span {{
                color: {p["switch_active_text"]} !important;
                -webkit-text-fill-color: {p["switch_active_text"]} !important;
            }}

            /* === Filter Inputs & Multiselect === */
            section[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="select"] > div,
            [data-testid="stMultiSelect"] [data-baseweb="select"] > div,
            [data-testid="stSelectbox"] [data-baseweb="select"] > div {{
                background-color: {p["bg_input"]} !important;
                border: 1px solid {p["border_strong"]} !important;
                border-radius: 9px !important;
                color: {p["text_primary"]} !important;
                min-height: 2.35rem !important;
                transition: border-color 0.15s ease, box-shadow 0.15s ease;
            }}
            section[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="select"] > div:hover,
            [data-testid="stMultiSelect"] [data-baseweb="select"] > div:hover,
            [data-testid="stSelectbox"] [data-baseweb="select"] > div:hover {{
                border-color: {p["accent"]} !important;
            }}
            section[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="select"] > div:focus-within,
            [data-testid="stMultiSelect"] [data-baseweb="select"] > div:focus-within,
            [data-testid="stSelectbox"] [data-baseweb="select"] > div:focus-within {{
                border-color: {p["accent"]} !important;
                box-shadow: 0 0 0 3px {focus_ring} !important;
            }}
            [data-testid="stMultiSelect"] input,
            [data-testid="stSelectbox"] input {{
                color: {p["text_primary"]} !important;
                -webkit-text-fill-color: {p["text_primary"]} !important;
                background-color: transparent !important;
                caret-color: {p["text_primary"]} !important;
            }}
            [data-testid="stMultiSelect"] input::placeholder,
            [data-testid="stSelectbox"] input::placeholder {{
                color: {p["placeholder"]} !important;
                -webkit-text-fill-color: {p["placeholder"]} !important;
            }}
            [data-baseweb="select"] > div > div:last-child svg,
            [data-testid="stMultiSelect"] [data-baseweb="select"] [title="Clear value"],
            [data-testid="stMultiSelect"] [data-baseweb="select"] [title="Clear all"],
            [data-baseweb="select"] svg {{
                color: {p["text_secondary"]} !important;
                fill: {p["text_secondary"]} !important;
            }}

            /* Selected Multiselect Tags (high-specificity override over Streamlit primaryColor!) */
            section[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="select"] span[data-baseweb="tag"],
            section[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="select"] div[data-baseweb="tag"],
            [data-testid="stMultiSelect"] [data-baseweb="select"] span[data-baseweb="tag"],
            [data-testid="stMultiSelect"] [data-baseweb="select"] div[data-baseweb="tag"],
            span[data-baseweb="tag"],
            div[data-baseweb="tag"] {{
                background: {p["tag_bg"]} !important;
                background-color: {p["tag_bg"]} !important;
                border: 1px solid {p["tag_border"]} !important;
                border-radius: 6px !important;
                color: {p["tag_text"]} !important;
                margin: 2px 3px 2px 0 !important;
                padding: 0 0.28rem !important;
                transition: background-color 0.12s ease, border-color 0.12s ease;
            }}
            section[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="select"] [data-baseweb="tag"]:hover,
            [data-testid="stMultiSelect"] [data-baseweb="select"] [data-baseweb="tag"]:hover,
            span[data-baseweb="tag"]:hover {{
                background: {p["tag_hover_bg"]} !important;
                background-color: {p["tag_hover_bg"]} !important;
                border-color: {p["accent"]} !important;
            }}
            section[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="select"] [data-baseweb="tag"] span,
            section[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="select"] [data-baseweb="tag"] div,
            section[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="select"] [data-baseweb="tag"] span[title],
            [data-testid="stMultiSelect"] [data-baseweb="select"] [data-baseweb="tag"] *,
            [data-baseweb="tag"] span,
            [data-baseweb="tag"] span[title],
            [data-baseweb="tag"] * {{
                color: {p["tag_text"]} !important;
                -webkit-text-fill-color: {p["tag_text"]} !important;
                font-weight: 600 !important;
                font-size: 0.77rem !important;
            }}
            section[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="select"] [data-baseweb="tag"] svg,
            section[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="select"] [data-baseweb="tag"] [role="presentation"],
            [data-baseweb="tag"] svg,
            [data-baseweb="tag"] svg path,
            [data-baseweb="tag"] [role="presentation"] {{
                color: {p["tag_close"]} !important;
                fill: {p["tag_close"]} !important;
                border-radius: 4px !important;
                opacity: 1 !important;
            }}
            section[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="select"] [data-baseweb="tag"] [role="presentation"]:hover,
            [data-baseweb="tag"] [role="presentation"]:hover {{
                background-color: {p["tag_close_hover_bg"]} !important;
            }}

            /* Dropdown Popovers & Option Menus */
            [data-baseweb="popover"],
            [data-baseweb="popover"] > div,
            [data-baseweb="menu"],
            ul[role="listbox"] {{
                background-color: {p["bg_popover"]} !important;
                color: {p["text_primary"]} !important;
                border-color: {p["border_strong"]} !important;
            }}
            [data-baseweb="popover"] {{
                border: 1px solid {p["border_strong"]} !important;
                border-radius: 9px !important;
                box-shadow: {popover_shadow} !important;
                overflow: hidden !important;
            }}
            [role="option"],
            [role="option"] *,
            [data-baseweb="menu"] li,
            [data-baseweb="menu"] li * {{
                background-color: {p["bg_popover"]} !important;
                color: {p["text_primary"]} !important;
                -webkit-text-fill-color: {p["text_primary"]} !important;
            }}
            [role="option"]:hover,
            [role="option"]:hover *,
            [role="option"][aria-selected="true"],
            [role="option"][aria-selected="true"] *,
            [data-baseweb="menu"] li:hover,
            [data-baseweb="menu"] li:hover *,
            [data-baseweb="menu"] li[aria-selected="true"],
            [data-baseweb="menu"] li[aria-selected="true"] * {{
                background-color: {p["bg_hover_soft"]} !important;
                color: {p["heading"]} !important;
                -webkit-text-fill-color: {p["heading"]} !important;
            }}

            /* Tooltips */
            [data-baseweb="tooltip"] div {{
                background-color: {p["bg_elevated"]} !important;
                color: {p["text_primary"]} !important;
                border: 1px solid {p["border_strong"]} !important;
            }}

            /* === Buttons (Reset All Filters & Controls) === */
            section[data-testid="stSidebar"] [data-testid="stButton"] button,
            [data-testid="stButton"] button,
            [data-testid="stBaseButton-secondary"] {{
                background-color: {p["btn_bg"]} !important;
                color: {p["btn_text"]} !important;
                border: 1px solid {p["btn_border"]} !important;
                border-radius: 8px !important;
                font-weight: 600 !important;
                font-size: 0.85rem !important;
                padding: 0.44rem 0.9rem !important;
                box-shadow: 0 1px 2px rgba(16, 43, 92, 0.05) !important;
                transition: all 0.15s ease !important;
            }}
            [data-testid="stButton"] button p,
            [data-testid="stButton"] button span {{
                color: inherit !important;
                -webkit-text-fill-color: inherit !important;
            }}
            section[data-testid="stSidebar"] [data-testid="stButton"] button:hover,
            [data-testid="stButton"] button:hover,
            [data-testid="stBaseButton-secondary"]:hover {{
                background-color: {p["btn_hover_bg"]} !important;
                border-color: {p["btn_hover_border"]} !important;
                color: {p["btn_hover_text"]} !important;
            }}
            [data-testid="stButton"] button:focus-visible,
            [data-testid="stBaseButton-secondary"]:focus-visible {{
                outline: 2px solid {p["accent"]} !important;
                outline-offset: 2px !important;
            }}
            [data-testid="stButton"] button:disabled {{
                background-color: {p["btn_disabled_bg"]} !important;
                color: {p["btn_disabled_text"]} !important;
                border-color: {p["border"]} !important;
                cursor: not-allowed !important;
            }}

            /* === Premium KPI Cards === */
            .kpi-card {{
                background: {p["bg_card"]};
                border: 1px solid {p["border"]};
                border-top: 3px solid {p["accent"]};
                border-radius: 12px;
                padding: 0.95rem 1.05rem 0.9rem 1.05rem;
                box-shadow: {p["shadow_card"]};
                min-height: 118px;
                height: 100%;
                margin-bottom: 0.65rem;
                display: flex;
                flex-direction: column;
                justify-content: space-between;
                transition: transform 0.15s ease, box-shadow 0.15s ease, border-color 0.15s ease;
            }}
            .kpi-card:hover {{
                transform: translateY(-1px);
                box-shadow: {p["shadow_card_hover"]};
                border-color: {p["border_strong"]};
            }}
            .kpi-top {{
                display: flex;
                align-items: flex-start;
                justify-content: space-between;
                gap: 0.5rem;
                margin-bottom: 0.42rem;
            }}
            .kpi-label {{
                font-size: 0.72rem;
                font-weight: 700;
                text-transform: uppercase;
                letter-spacing: 0.05em;
                color: {p["text_muted"]};
                line-height: 1.3;
            }}
            .kpi-icon-badge {{
                width: 28px;
                height: 28px;
                min-width: 28px;
                border-radius: 8px;
                display: inline-flex;
                align-items: center;
                justify-content: center;
            }}
            .kpi-icon-badge svg {{
                width: 15px;
                height: 15px;
            }}
            .kpi-value {{
                font-size: 1.54rem;
                font-weight: 700;
                letter-spacing: -0.02em;
                color: {p["text_primary"]};
                line-height: 1.15;
                margin-bottom: 0.3rem;
                word-break: break-word;
            }}
            .kpi-sub {{
                font-size: 0.77rem;
                color: {p["text_muted"]};
                line-height: 1.35;
            }}

            /* === Callout & Methodology Banners === */
            .note-box,
            .warn-box {{
                display: flex;
                align-items: flex-start;
                gap: 0.65rem;
                padding: 0.85rem 1.05rem;
                border-radius: 10px;
                font-size: 0.88rem;
                line-height: 1.48;
                margin: 0.55rem 0 1.15rem 0;
                box-shadow: {p["shadow_card"]};
            }}
            .note-box {{
                background: {p["note_bg"]};
                border: 1px solid {p["border"]};
                border-left: 4px solid {p["note_border"]};
                color: {p["note_text"]};
            }}
            .note-box .callout-icon svg {{
                stroke: {p["note_border"]} !important;
            }}
            .note-box strong, .note-box span, .note-box em {{
                color: {p["note_text"]} !important;
            }}
            .warn-box {{
                background: {p["warn_bg"]};
                border: 1px solid {p["border"]};
                border-left: 4px solid {p["warn_border"]};
                color: {p["warn_text"]};
            }}
            .warn-box .callout-icon svg {{
                stroke: {p["warn_border"]} !important;
            }}
            .warn-box strong, .warn-box span, .warn-box em {{
                color: {p["warn_text"]} !important;
            }}
            .callout-icon {{
                margin-top: 0.12rem;
                flex-shrink: 0;
                display: inline-flex;
            }}
            .callout-icon svg {{
                width: 17px;
                height: 17px;
            }}
            .callout-body {{
                flex: 1;
                min-width: 0;
            }}
            .insight-box {{
                background: {p["bg_card"]};
                border: 1px solid {p["border"]};
                border-left: 4px solid {p["accent"]};
                border-radius: 0 10px 10px 0;
                padding: 0.95rem 1.15rem;
                margin-top: 0.55rem;
                font-size: 0.9rem;
                color: {p["text_primary"]};
                box-shadow: {p["shadow_card"]};
            }}
            .insight-box li, .insight-box strong {{
                color: {p["text_primary"]} !important;
            }}

            /* === Navigation Cards === */
            .nav-card {{
                background: {p["bg_card"]};
                border: 1px solid {p["border"]};
                border-top: 3px solid {p["accent_secondary"]};
                border-radius: 11px;
                padding: 1rem 1.1rem;
                height: 100%;
                min-height: 112px;
                margin-bottom: 0.65rem;
                box-shadow: {p["shadow_card"]};
                transition: transform 0.15s ease, box-shadow 0.15s ease, border-color 0.15s ease;
            }}
            .nav-card:hover {{
                transform: translateY(-1px);
                box-shadow: {p["shadow_card_hover"]};
                border-color: {p["border_strong"]};
            }}
            .nav-card h4 {{
                margin: 0 0 0.35rem 0;
                color: {p["heading"]} !important;
                font-size: 0.96rem;
                font-weight: 700;
            }}
            .nav-card p {{
                margin: 0;
                font-size: 0.84rem;
                color: {p["text_muted"]} !important;
                line-height: 1.45;
            }}

            /* === Section Headings === */
            .section-title {{
                display: flex;
                align-items: center;
                gap: 0.5rem;
                font-size: 1.06rem;
                font-weight: 700;
                letter-spacing: -0.01em;
                color: {p["heading"]};
                margin: 1.15rem 0 0.6rem 0;
                border-bottom: 2px solid {p["border"]};
                padding-bottom: 0.36rem;
            }}
            .section-title-icon {{
                display: inline-flex;
                align-items: center;
                color: {p["accent"]};
            }}
            .section-title-icon svg {{
                width: 17px;
                height: 17px;
                stroke: {p["accent"]} !important;
            }}

            /* === Plotly Chart Cards === */
            [data-testid="stPlotlyChart"] {{
                background-color: {p["chart_paper_bg"]} !important;
                border: 1px solid {p["border"]} !important;
                border-radius: 12px !important;
                padding: 0.45rem 0.55rem !important;
                box-shadow: {p["shadow_card"]} !important;
                overflow: hidden !important;
            }}

            /* === Expanders === */
            [data-testid="stExpander"],
            [data-testid="stExpander"] details {{
                background-color: {p["bg_card"]} !important;
                border: 1px solid {p["border"]} !important;
                border-radius: 10px !important;
                color: {p["text_primary"]} !important;
                box-shadow: {p["shadow_card"]} !important;
            }}
            [data-testid="stExpander"] summary,
            [data-testid="stExpander"] summary p {{
                color: {p["heading"]} !important;
                font-weight: 600 !important;
            }}
            [data-testid="stExpander"] summary:hover {{
                background-color: {p["bg_hover_soft"]} !important;
            }}
            [data-testid="stExpander"] summary svg {{
                color: {p["text_secondary"]} !important;
                fill: {p["text_secondary"]} !important;
            }}

            /* === Streamlit Alerts === */
            [data-testid="stAlert"] {{
                background-color: {p["info_bg"]} !important;
                border: 1px solid {p["info_border"]} !important;
                border-radius: 10px !important;
                color: {p["info_text"]} !important;
            }}
            [data-testid="stAlert"] p,
            [data-testid="stAlert"] strong {{
                color: {p["info_text"]} !important;
            }}

            /* === Tables & DataFrames === */
            [data-testid="stDataFrame"] {{
                background-color: {p["table_row_bg"]} !important;
                border: 1px solid {p["table_border"]} !important;
                border-radius: 10px !important;
                padding: 3px !important;
                box-shadow: {p["shadow_card"]} !important;
                --gdg-bg-cell: {p["table_row_bg"]};
                --gdg-bg-cell-medium: {p["table_row_alt_bg"]};
                --gdg-bg-header: {p["table_header_bg"]};
                --gdg-bg-header-has-focus: {p["table_header_bg"]};
                --gdg-bg-header-hovered: {p["banner_end"] if not dark else p["bg_hover"]};
                --gdg-text-dark: {p["table_text"]};
                --gdg-text-medium: {p["text_secondary"]};
                --gdg-text-light: {p["text_muted"]};
                --gdg-text-header: {p["table_header_text"]};
                --gdg-border-color: {p["table_border"]};
            }}
            [data-testid="stTable"] table {{
                width: 100%;
                border-collapse: collapse;
                background-color: {p["table_row_bg"]} !important;
                color: {p["table_text"]} !important;
                border: 1px solid {p["table_border"]} !important;
                border-radius: 10px;
                overflow: hidden;
            }}
            [data-testid="stTable"] thead th {{
                background-color: {p["table_header_bg"]} !important;
                color: {p["table_header_text"]} !important;
                border-bottom: 1px solid {p["table_border"]} !important;
                padding: 0.65rem 0.75rem !important;
                font-weight: 600;
            }}
            [data-testid="stTable"] tbody tr:nth-child(even) td {{
                background-color: {p["table_row_alt_bg"]} !important;
            }}
            [data-testid="stTable"] tbody td {{
                color: {p["table_text"]} !important;
                padding: 0.55rem 0.75rem !important;
                border-bottom: 1px solid {p["border"]} !important;
            }}

            /* Scrollbars */
            ::-webkit-scrollbar {{
                width: 8px;
                height: 8px;
            }}
            ::-webkit-scrollbar-track {{
                background: {p["scrollbar_track"]};
            }}
            ::-webkit-scrollbar-thumb {{
                background: {p["scrollbar_thumb"]};
                border-radius: 4px;
            }}

            /* === Responsive Breakpoints (1440px, 1280px, <=1100px, <=768px) === */
            @media (max-width: 1280px) {{
                .block-container {{
                    padding-left: 1.5rem;
                    padding-right: 1.5rem;
                }}
                .kpi-value {{
                    font-size: 1.38rem;
                }}
                .stApp div.dash-header h1,
                .stApp div.dash-header h1.hero-title {{
                    font-size: 1.44rem !important;
                }}
            }}
            @media (max-width: 1100px) {{
                .block-container {{
                    padding-left: 1.15rem;
                    padding-right: 1.15rem;
                }}
                .kpi-card {{
                    min-height: 112px;
                    padding: 0.85rem 0.9rem;
                }}
                .kpi-value {{
                    font-size: 1.28rem;
                }}
                .stApp div.dash-header h1,
                .stApp div.dash-header h1.hero-title {{
                    font-size: 1.32rem !important;
                }}
            }}
            @media (max-width: 768px) {{
                .block-container {{
                    padding-top: 1rem;
                    padding-left: 0.75rem;
                    padding-right: 0.75rem;
                }}
                .stApp div.dash-header,
                div.dash-header {{
                    padding: 1rem 1.05rem !important;
                }}
                .stApp div.dash-header h1,
                .stApp div.dash-header h1.hero-title {{
                    font-size: 1.16rem !important;
                }}
                .stApp div.dash-header p,
                .stApp div.dash-header p.hero-subtitle {{
                    font-size: 0.82rem !important;
                }}
                .kpi-card {{
                    min-height: auto;
                }}
                .kpi-value {{
                    font-size: 1.18rem;
                }}
                [data-testid="stSegmentedControl"] button {{
                    font-size: 0.76rem !important;
                    padding: 0.3rem 0.35rem !important;
                }}
            }}
        </style>
    """


def apply_theme(theme: str | None = None) -> dict[str, str]:
    """Inject the active theme CSS into the Streamlit page and return its palette."""
    active = theme if theme in PALETTES else get_current_theme()
    st.markdown(build_theme_css(active), unsafe_allow_html=True)
    return get_theme_palette(active)


def get_heatmap_colorscale(
    variant: str = "primary",
    theme: str | None = None,
) -> list[list[float | str]]:
    """Return high-contrast, theme-appropriate heatmap colorscales."""
    dark = is_dark_mode(theme)
    if variant == "secondary":
        if dark:
            return [
                [0.0, "#1E293B"],
                [0.35, "#5B3418"],
                [0.7, "#9A3412"],
                [1.0, "#C2410C"],
            ]
        return [
            [0.0, "#FFF7ED"],
            [0.35, "#FFEDD5"],
            [0.7, "#FDBA74"],
            [1.0, "#FB923C"],
        ]
    # Primary blue / slate scale (readable text across every stop)
    if dark:
        return [
            [0.0, "#1E293B"],
            [0.35, "#1E3A5F"],
            [0.7, "#1D4ED8"],
            [1.0, "#0369A1"],
        ]
    return [
        [0.0, "#F0F5FC"],
        [0.35, "#DBEAFE"],
        [0.7, "#93C5FD"],
        [1.0, "#60A5FA"],
    ]


def style_plotly_fig(
    fig: go.Figure,
    height: int = 360,
    theme: str | None = None,
) -> go.Figure:
    """Apply active Light/Dark theme styling consistently to any Plotly figure."""
    p = get_theme_palette(theme)
    fig.update_layout(
        height=height,
        template=p["plotly_template"],
        paper_bgcolor=p["chart_paper_bg"],
        plot_bgcolor=p["chart_plot_bg"],
        font=dict(
            family="Segoe UI, Inter, Arial, sans-serif",
            color=p["chart_text"],
            size=12,
        ),
        title=dict(
            font=dict(size=14, color=p["chart_title"]),
            x=0.02,
            xanchor="left",
        ),
        margin=dict(l=46, r=30, t=58, b=48),
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.16,
            xanchor="center",
            x=0.5,
            font=dict(size=11, color=p["chart_text"]),
            bgcolor="rgba(0,0,0,0)",
        ),
        hoverlabel=dict(
            bgcolor=p["chart_hover_bg"],
            bordercolor=p["chart_hover_border"],
            font_size=12,
            font_color=p["chart_hover_text"],
        ),
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor=p["chart_axis"],
        tickfont=dict(color=p["chart_text"], size=11),
        title_font=dict(color=p["chart_muted"], size=12),
        zerolinecolor=p["chart_grid"],
    )
    fig.update_yaxes(
        gridcolor=p["chart_grid"],
        linecolor=p["chart_axis"],
        tickfont=dict(color=p["chart_text"], size=11),
        title_font=dict(color=p["chart_muted"], size=12),
        zerolinecolor=p["chart_grid"],
    )

    # Keep annotations (e.g. benchmark lines) crisp in both themes
    if fig.layout.annotations:
        updated_annotations: list[dict[str, Any]] = []
        for ann in fig.layout.annotations:
            ann_dict = ann.to_plotly_json()
            ann_font = ann_dict.get("font", {}) or {}
            ann_font["color"] = p["chart_text"]
            ann_dict["font"] = ann_font
            ann_dict.setdefault("bgcolor", p["chart_annotation_bg"])
            ann_dict.setdefault("bordercolor", p["chart_annotation_border"])
            ann_dict.setdefault("borderpad", 3)
            updated_annotations.append(ann_dict)
        fig.update_layout(annotations=updated_annotations)

    # Ensure bar outside & inside labels stay legible in both themes
    for trace in fig.data:
        if getattr(trace, "type", None) == "bar":
            pos = getattr(trace, "textposition", None)
            if pos == "outside":
                trace.update(textfont=dict(color=p["chart_text"], size=11))
            elif pos == "inside":
                inside_color = "#0F172A" if is_dark_mode(theme) else "#FFFFFF"
                trace.update(textfont=dict(color=inside_color, size=11))
    return fig


def style_dataframe_for_theme(
    df: pd.DataFrame,
    theme: str | None = None,
) -> pd.io.formats.style.Styler:
    """Apply alternating theme-matched row & text colors to a DataFrame Styler.

    Ensures ``st.dataframe`` adapts cleanly to both Light Mode and Dark Mode even
    when rendered onto Streamlit's canvas grid, while preserving numeric sorting.
    """
    p = get_theme_palette(theme)
    row_bg = p["table_row_bg"]
    alt_bg = p["table_row_alt_bg"]
    txt = p["table_text"]
    border = p["table_border"]
    hdr_bg = p["table_header_bg"]
    hdr_txt = p["table_header_text"]

    def _stripe_rows(data: pd.DataFrame) -> pd.DataFrame:
        styles = pd.DataFrame("", index=data.index, columns=data.columns)
        for pos in range(len(data)):
            bg = alt_bg if pos % 2 == 1 else row_bg
            styles.iloc[pos, :] = f"background-color: {bg}; color: {txt};"
        return styles

    styler = (
        df.style.apply(_stripe_rows, axis=None)
        .set_properties(**{"color": txt, "border-color": border, "padding": "6px 10px"})
        .set_table_styles(
            [
                {
                    "selector": "th",
                    "props": [
                        ("background-color", hdr_bg),
                        ("color", hdr_txt),
                        ("border-color", border),
                        ("font-weight", "600"),
                        ("padding", "8px 10px"),
                    ],
                },
                {
                    "selector": "td",
                    "props": [
                        ("border-color", border),
                        ("color", txt),
                        ("padding", "6px 10px"),
                    ],
                },
            ]
        )
    )
    return styler

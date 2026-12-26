"""Centralized Light / Dark theme management for the Streamlit dashboard.

Provides a single source of truth for:
- Persistent theme state (``st.session_state``) across all five pages
- Enterprise Light Mode and Dark Mode color palettes
- Shared sidebar theme switcher control
- Stable CSS generation (no hashed Emotion class names)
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

LIGHT_PALETTE: dict[str, str] = {
    "mode": LIGHT_MODE,
    "color_scheme": "light",
    # Brand & accents
    "navy": "#1B365D",
    "navy_soft": "#2A4D7C",
    "blue": "#2B6CB0",
    "sky": "#3B82F6",
    "accent": "#1B365D",
    "accent_secondary": "#2B6CB0",
    "accent_hover": "#152C4E",
    # Semantic / chart series
    "early": "#2E86AB",
    "on_time": "#2F855A",
    "delayed": "#C53030",
    "canceled": "#64748B",
    "actual": "#C05621",
    "scheduled": "#2B6CB0",
    "neutral": "#94A3B8",
    "success": "#2F855A",
    "warning": "#B7791F",
    "error": "#C53030",
    # Surfaces
    "bg_page": "#F8FAFC",
    "bg_sidebar": "#F1F5F9",
    "bg_header": "#F8FAFC",
    "bg_card": "#FFFFFF",
    "bg_elevated": "#FFFFFF",
    "bg_input": "#FFFFFF",
    "bg_popover": "#FFFFFF",
    "bg_hover": "#E2E8F0",
    "bg_hover_soft": "#EEF2F7",
    # Banner
    "banner_start": "#1B365D",
    "banner_end": "#2A4D7C",
    "banner_border": "#1B365D",
    "banner_text": "#FFFFFF",
    "banner_sub": "#E2E8F0",
    "shadow_banner": "0 4px 12px rgba(27, 54, 93, 0.14)",
    "shadow_card": "0 1px 4px rgba(15, 23, 42, 0.06)",
    # Text
    "heading": "#1B365D",
    "text_primary": "#0F172A",
    "text_secondary": "#334155",
    "text_muted": "#475569",
    "placeholder": "#64748B",
    # Borders
    "border": "#E2E8F0",
    "border_strong": "#CBD5E1",
    # Multiselect tags (enterprise navy-blue, never bright red)
    "tag_bg": "#DCE8F7",
    "tag_text": "#1B365D",
    "tag_border": "#A3C2E8",
    "tag_close": "#1B365D",
    "tag_close_hover_bg": "#C2D8F2",
    # Buttons
    "btn_bg": "#FFFFFF",
    "btn_text": "#1B365D",
    "btn_border": "#CBD5E1",
    "btn_hover_bg": "#EBF2FA",
    "btn_hover_border": "#2B6CB0",
    "btn_hover_text": "#0F2942",
    "btn_disabled_bg": "#F1F5F9",
    "btn_disabled_text": "#94A3B8",
    # Theme switcher
    "switch_bg": "#E2E8F0",
    "switch_border": "#CBD5E1",
    "switch_active_bg": "#1B365D",
    "switch_active_text": "#FFFFFF",
    "switch_inactive_text": "#334155",
    # Callouts & inline code
    "note_bg": "#EFF6FF",
    "note_border": "#2B6CB0",
    "note_text": "#0F172A",
    "warn_bg": "#FEF3C7",
    "warn_border": "#D97706",
    "warn_text": "#78350F",
    "info_bg": "#EFF6FF",
    "info_border": "#2B6CB0",
    "info_text": "#1E3A5F",
    "error_bg": "#FEE2E2",
    "error_border": "#C53030",
    "error_text": "#7F1D1D",
    "code_bg": "#E2E8F0",
    "code_text": "#1B365D",
    "code_border": "#CBD5E1",
    # Tables
    "table_header_bg": "#E2E8F0",
    "table_header_text": "#0F172A",
    "table_row_bg": "#FFFFFF",
    "table_row_alt_bg": "#F8FAFC",
    "table_text": "#0F172A",
    "table_border": "#CBD5E1",
    # Plotly
    "plotly_template": "plotly_white",
    "chart_paper_bg": "#FFFFFF",
    "chart_plot_bg": "#FFFFFF",
    "chart_grid": "#E2E8F0",
    "chart_axis": "#CBD5E1",
    "chart_text": "#0F172A",
    "chart_muted": "#475569",
    "chart_title": "#1B365D",
    "chart_hover_bg": "#FFFFFF",
    "chart_hover_text": "#0F172A",
    "chart_hover_border": "#CBD5E1",
    "chart_ref_line": "#1B365D",
    "chart_annotation_bg": "rgba(255, 255, 255, 0.90)",
    "chart_annotation_border": "#CBD5E1",
    "heatmap_text_color": "#0F172A",
    # Scrollbar
    "scrollbar_track": "#F1F5F9",
    "scrollbar_thumb": "#CBD5E1",
}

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
    "banner_border": "#334155",
    "banner_text": "#F8FAFC",
    "banner_sub": "#CBD5E1",
    "shadow_banner": "0 4px 16px rgba(2, 6, 23, 0.45)",
    "shadow_card": "0 2px 6px rgba(2, 6, 23, 0.35)",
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
    """Render a persistent Light / Dark Mode switcher at the top of the sidebar."""
    current = init_theme_state()
    st.session_state[THEME_WIDGET_KEY] = current

    with st.sidebar:
        st.markdown(
            '<div class="sidebar-brand-title">Logistics Analytics</div>'
            '<div class="sidebar-brand-sub">Global Supply Chain Operations</div>',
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
    """Generate complete theme CSS using stable ``data-testid`` / BaseWeb selectors."""
    p = get_theme_palette(theme)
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
                padding-top: 1.4rem;
                padding-bottom: 2.5rem;
                max-width: 1440px;
            }}

            /* === Base Typography & Markdown === */
            .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6 {{
                color: {p["heading"]} !important;
            }}
            .stApp p,
            .stApp li,
            .stApp span:not([data-baseweb="tag"] span),
            .stApp [data-testid="stMarkdownContainer"],
            .stApp [data-testid="stMarkdownContainer"] p,
            .stApp [data-testid="stMarkdownContainer"] li,
            .stApp [data-testid="stMarkdownContainer"] strong {{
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
            }}
            .stApp code {{
                background-color: {p["code_bg"]} !important;
                color: {p["code_text"]} !important;
                border: 1px solid {p["code_border"]} !important;
                border-radius: 4px;
                padding: 0.08rem 0.35rem;
                font-size: 0.85em;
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
            section[data-testid="stSidebar"] h1,
            section[data-testid="stSidebar"] h2,
            section[data-testid="stSidebar"] h3,
            section[data-testid="stSidebar"] h4,
            section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h3 {{
                color: {p["heading"]} !important;
            }}
            section[data-testid="stSidebar"] p,
            section[data-testid="stSidebar"] label,
            section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
            section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] label,
            section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
            section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] strong {{
                color: {p["text_primary"]} !important;
            }}
            section[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
            section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p,
            section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] strong {{
                color: {p["text_muted"]} !important;
            }}
            section[data-testid="stSidebar"] svg {{
                fill: {p["text_secondary"]} !important;
                color: {p["text_secondary"]} !important;
            }}
            section[data-testid="stSidebar"] [data-testid="stTooltipIcon"] svg {{
                color: {p["text_muted"]} !important;
                fill: {p["text_muted"]} !important;
            }}
            section[data-testid="stSidebar"] hr {{
                border-color: {p["border"]} !important;
                margin: 0.75rem 0 !important;
            }}

            .sidebar-brand-title {{
                font-size: 1.02rem;
                font-weight: 700;
                color: {p["heading"]};
                letter-spacing: -0.01em;
                margin-bottom: 0.1rem;
            }}
            .sidebar-brand-sub {{
                font-size: 0.78rem;
                color: {p["text_muted"]};
                margin-bottom: 0.7rem;
            }}

            /* Sidebar Multipage Nav */
            [data-testid="stSidebarNav"] {{
                background-color: {p["bg_sidebar"]} !important;
                border-bottom: 1px solid {p["border"]} !important;
                padding-bottom: 0.45rem !important;
                margin-bottom: 0.35rem !important;
            }}
            [data-testid="stSidebarNav"] a {{
                color: {p["text_secondary"]} !important;
                border-radius: 6px !important;
                margin: 0.1rem 0.4rem !important;
                transition: background-color 0.15s ease, color 0.15s ease;
            }}
            [data-testid="stSidebarNav"] a span {{
                color: {p["text_secondary"]} !important;
            }}
            [data-testid="stSidebarNav"] a:hover {{
                background-color: {p["bg_hover"]} !important;
                color: {p["heading"]} !important;
            }}
            [data-testid="stSidebarNav"] a[aria-current="page"] {{
                background-color: {p["tag_bg"]} !important;
                border-left: 3px solid {p["accent"]} !important;
            }}
            [data-testid="stSidebarNav"] a[aria-current="page"] span {{
                color: {p["tag_text"]} !important;
                font-weight: 600 !important;
            }}
            [data-testid="stSidebarCollapseButton"] button,
            [data-testid="collapsedControl"] button {{
                color: {p["text_secondary"]} !important;
                background-color: transparent !important;
            }}

            /* === Theme Switcher (Segmented Control & Radio fallback) === */
            [data-testid="stSegmentedControl"] [data-baseweb="button-group"] {{
                background-color: {p["switch_bg"]} !important;
                border: 1px solid {p["switch_border"]} !important;
                border-radius: 8px !important;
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
                padding: 0.35rem 0.5rem !important;
                transition: background-color 0.15s ease, color 0.15s ease !important;
                box-shadow: none !important;
            }}
            [data-testid="stSegmentedControl"] button p,
            [data-testid="stSegmentedControl"] button span {{
                color: inherit !important;
            }}
            [data-testid="stSegmentedControl"] button:hover {{
                background-color: {p["bg_hover"]} !important;
                color: {p["text_primary"]} !important;
            }}
            [data-testid="stSegmentedControl"] button[aria-pressed="true"],
            [data-testid="stSegmentedControl"] button[kind="segmented_controlActive"] {{
                background-color: {p["switch_active_bg"]} !important;
                color: {p["switch_active_text"]} !important;
                box-shadow: 0 1px 3px rgba(0, 0, 0, 0.18) !important;
            }}
            [data-testid="stSegmentedControl"] button[aria-pressed="true"] p,
            [data-testid="stSegmentedControl"] button[aria-pressed="true"] span,
            [data-testid="stSegmentedControl"] button[kind="segmented_controlActive"] p,
            [data-testid="stSegmentedControl"] button[kind="segmented_controlActive"] span {{
                color: {p["switch_active_text"]} !important;
            }}

            /* === Filter Inputs & Multiselect === */
            [data-testid="stMultiSelect"] [data-baseweb="select"] > div,
            [data-testid="stSelectbox"] [data-baseweb="select"] > div {{
                background-color: {p["bg_input"]} !important;
                border: 1px solid {p["border_strong"]} !important;
                border-radius: 8px !important;
                color: {p["text_primary"]} !important;
                min-height: 2.35rem !important;
                transition: border-color 0.15s ease, box-shadow 0.15s ease;
            }}
            [data-testid="stMultiSelect"] [data-baseweb="select"] > div:hover,
            [data-testid="stSelectbox"] [data-baseweb="select"] > div:hover {{
                border-color: {p["accent_secondary"]} !important;
            }}
            [data-testid="stMultiSelect"] [data-baseweb="select"] > div:focus-within,
            [data-testid="stSelectbox"] [data-baseweb="select"] > div:focus-within {{
                border-color: {p["accent"]} !important;
                box-shadow: 0 0 0 2px rgba(43, 108, 176, 0.22) !important;
            }}
            [data-testid="stMultiSelect"] input,
            [data-testid="stSelectbox"] input {{
                color: {p["text_primary"]} !important;
                background-color: transparent !important;
                caret-color: {p["text_primary"]} !important;
            }}
            [data-testid="stMultiSelect"] input::placeholder,
            [data-testid="stSelectbox"] input::placeholder {{
                color: {p["placeholder"]} !important;
            }}
            [data-baseweb="select"] svg {{
                color: {p["text_secondary"]} !important;
                fill: {p["text_secondary"]} !important;
            }}

            /* Selected Multiselect Tags (NO bright red!) */
            [data-baseweb="tag"] {{
                background-color: {p["tag_bg"]} !important;
                border: 1px solid {p["tag_border"]} !important;
                border-radius: 6px !important;
                color: {p["tag_text"]} !important;
                margin: 2px 3px 2px 0 !important;
                padding: 0 0.25rem !important;
            }}
            [data-baseweb="tag"] span {{
                color: {p["tag_text"]} !important;
                font-weight: 500 !important;
                font-size: 0.78rem !important;
            }}
            [data-baseweb="tag"] [role="presentation"],
            [data-baseweb="tag"] svg {{
                color: {p["tag_close"]} !important;
                fill: {p["tag_close"]} !important;
                border-radius: 4px !important;
            }}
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
                border-radius: 8px !important;
                box-shadow: 0 10px 25px rgba(15, 23, 42, 0.22) !important;
                overflow: hidden !important;
            }}
            [role="option"],
            [data-baseweb="menu"] li {{
                background-color: {p["bg_popover"]} !important;
                color: {p["text_primary"]} !important;
            }}
            [role="option"]:hover,
            [role="option"][aria-selected="true"],
            [data-baseweb="menu"] li:hover,
            [data-baseweb="menu"] li[aria-selected="true"] {{
                background-color: {p["bg_hover_soft"]} !important;
                color: {p["heading"]} !important;
            }}

            /* Tooltips */
            [data-baseweb="tooltip"] div {{
                background-color: {p["bg_elevated"]} !important;
                color: {p["text_primary"]} !important;
                border: 1px solid {p["border_strong"]} !important;
            }}

            /* === Buttons (Reset All Filters & Controls) === */
            [data-testid="stButton"] button,
            [data-testid="stBaseButton-secondary"] {{
                background-color: {p["btn_bg"]} !important;
                color: {p["btn_text"]} !important;
                border: 1px solid {p["btn_border"]} !important;
                border-radius: 8px !important;
                font-weight: 600 !important;
                font-size: 0.86rem !important;
                padding: 0.42rem 0.85rem !important;
                transition: all 0.15s ease !important;
            }}
            [data-testid="stButton"] button p,
            [data-testid="stButton"] button span {{
                color: inherit !important;
            }}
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

            /* === Banner Header === */
            .dash-header {{
                background: linear-gradient(135deg, {p["banner_start"]} 0%, {p["banner_end"]} 100%);
                color: {p["banner_text"]};
                border: 1px solid {p["banner_border"]};
                padding: 1.15rem 1.5rem;
                border-radius: 10px;
                margin-bottom: 1.1rem;
                box-shadow: {p["shadow_banner"]};
            }}
            .dash-header h1 {{
                font-size: 1.55rem;
                font-weight: 700;
                margin: 0 0 0.25rem 0;
                color: {p["banner_text"]} !important;
                line-height: 1.25;
            }}
            .dash-header p {{
                margin: 0;
                font-size: 0.92rem;
                color: {p["banner_sub"]} !important;
            }}

            /* === KPI Cards === */
            .kpi-card {{
                background: {p["bg_card"]};
                border: 1px solid {p["border"]};
                border-top: 3px solid {p["accent"]};
                border-radius: 9px;
                padding: 0.85rem 1rem;
                box-shadow: {p["shadow_card"]};
                height: 100%;
                margin-bottom: 0.55rem;
                transition: border-color 0.15s ease, box-shadow 0.15s ease;
            }}
            .kpi-label {{
                font-size: 0.76rem;
                font-weight: 600;
                text-transform: uppercase;
                letter-spacing: 0.04em;
                color: {p["text_muted"]};
                margin-bottom: 0.25rem;
            }}
            .kpi-value {{
                font-size: 1.52rem;
                font-weight: 700;
                color: {p["text_primary"]};
                line-height: 1.15;
                margin-bottom: 0.22rem;
                word-break: break-word;
            }}
            .kpi-sub {{
                font-size: 0.78rem;
                color: {p["text_muted"]};
                line-height: 1.3;
            }}

            /* === Callout & Insight Boxes === */
            .note-box {{
                background: {p["note_bg"]};
                border: 1px solid {p["border"]};
                border-left: 4px solid {p["note_border"]};
                padding: 0.75rem 1rem;
                border-radius: 0 8px 8px 0;
                font-size: 0.88rem;
                color: {p["note_text"]};
                margin: 0.6rem 0 1rem 0;
            }}
            .note-box strong, .note-box span, .note-box em {{
                color: {p["note_text"]} !important;
            }}
            .warn-box {{
                background: {p["warn_bg"]};
                border: 1px solid {p["border"]};
                border-left: 4px solid {p["warn_border"]};
                padding: 0.75rem 1rem;
                border-radius: 0 8px 8px 0;
                font-size: 0.88rem;
                color: {p["warn_text"]};
                margin: 0.6rem 0 1rem 0;
            }}
            .warn-box strong, .warn-box span, .warn-box em {{
                color: {p["warn_text"]} !important;
            }}
            .insight-box {{
                background: {p["bg_card"]};
                border: 1px solid {p["border"]};
                border-left: 4px solid {p["accent"]};
                border-radius: 0 8px 8px 0;
                padding: 0.9rem 1.1rem;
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
                border-radius: 9px;
                padding: 0.95rem 1.05rem;
                height: 100%;
                margin-bottom: 0.65rem;
                box-shadow: {p["shadow_card"]};
            }}
            .nav-card h4 {{
                margin: 0 0 0.3rem 0;
                color: {p["heading"]} !important;
                font-size: 0.98rem;
            }}
            .nav-card p {{
                margin: 0;
                font-size: 0.84rem;
                color: {p["text_muted"]} !important;
                line-height: 1.4;
            }}

            .section-title {{
                font-size: 1.05rem;
                font-weight: 700;
                color: {p["heading"]};
                margin: 1rem 0 0.5rem 0;
                border-bottom: 2px solid {p["border"]};
                padding-bottom: 0.28rem;
            }}

            /* === Plotly Chart Cards === */
            [data-testid="stPlotlyChart"] {{
                background-color: {p["chart_paper_bg"]} !important;
                border: 1px solid {p["border"]} !important;
                border-radius: 10px !important;
                padding: 0.35rem 0.45rem !important;
                box-shadow: {p["shadow_card"]} !important;
                overflow: hidden !important;
            }}

            /* === Expanders === */
            [data-testid="stExpander"],
            [data-testid="stExpander"] details {{
                background-color: {p["bg_card"]} !important;
                border: 1px solid {p["border"]} !important;
                border-radius: 8px !important;
                color: {p["text_primary"]} !important;
            }}
            [data-testid="stExpander"] summary,
            [data-testid="stExpander"] summary p {{
                color: {p["text_primary"]} !important;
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
                border-radius: 8px !important;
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
                border-radius: 8px !important;
                padding: 2px !important;
                box-shadow: {p["shadow_card"]} !important;
                --gdg-bg-cell: {p["table_row_bg"]};
                --gdg-bg-cell-medium: {p["table_row_alt_bg"]};
                --gdg-bg-header: {p["table_header_bg"]};
                --gdg-bg-header-has-focus: {p["bg_hover"]};
                --gdg-bg-header-hovered: {p["bg_hover"]};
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
                border-radius: 8px;
                overflow: hidden;
            }}
            [data-testid="stTable"] thead th {{
                background-color: {p["table_header_bg"]} !important;
                color: {p["table_header_text"]} !important;
                border-bottom: 1px solid {p["table_border"]} !important;
                font-weight: 600;
            }}
            [data-testid="stTable"] tbody tr:nth-child(even) td {{
                background-color: {p["table_row_alt_bg"]} !important;
            }}
            [data-testid="stTable"] tbody td {{
                color: {p["table_text"]} !important;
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

            /* === Responsive Breakpoints === */
            @media (max-width: 1100px) {{
                .block-container {{
                    padding-left: 1.25rem;
                    padding-right: 1.25rem;
                }}
                .kpi-value {{
                    font-size: 1.32rem;
                }}
                .dash-header h1 {{
                    font-size: 1.35rem;
                }}
            }}
            @media (max-width: 768px) {{
                .block-container {{
                    padding-top: 1rem;
                    padding-left: 0.75rem;
                    padding-right: 0.75rem;
                }}
                .dash-header {{
                    padding: 0.9rem 1rem;
                }}
                .dash-header h1 {{
                    font-size: 1.18rem;
                }}
                .dash-header p {{
                    font-size: 0.82rem;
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
        [0.0, "#F1F5F9"],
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
        margin=dict(l=44, r=30, t=58, b=48),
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
        .set_properties(**{"color": txt, "border-color": border})
        .set_table_styles(
            [
                {
                    "selector": "th",
                    "props": [
                        ("background-color", hdr_bg),
                        ("color", hdr_txt),
                        ("border-color", border),
                        ("font-weight", "600"),
                    ],
                },
                {
                    "selector": "td",
                    "props": [
                        ("border-color", border),
                        ("color", txt),
                    ],
                },
            ]
        )
    )
    return styler

"""Unit and AppTest regression tests for Light Mode / Dark Mode theming."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import pytest

from backend.src.data_loader import DEFAULT_PROCESSED_DATA_PATH
from frontend.theme_manager import (
    DARK_MODE,
    DARK_PALETTE,
    DEFAULT_THEME,
    LIGHT_MODE,
    LIGHT_PALETTE,
    THEME_STATE_KEY,
    build_theme_css,
    get_heatmap_colorscale,
    get_theme_palette,
    style_dataframe_for_theme,
    style_plotly_fig,
)

ALL_SCRIPTS = (
    "frontend/app.py",
    "frontend/pages/1_Delivery_Overview.py",
    "frontend/pages/2_Delay_Risk_Analysis.py",
    "frontend/pages/3_Shipping_Mode_Comparison.py",
    "frontend/pages/4_Regional_Analysis.py",
    "frontend/pages/5_Customer_Segment_Analysis.py",
)


def test_theme_palettes_parity_and_contrast_hygiene() -> None:
    assert DEFAULT_THEME == LIGHT_MODE
    assert set(LIGHT_PALETTE.keys()) == set(DARK_PALETTE.keys())
    assert LIGHT_PALETTE["bg_page"] != DARK_PALETTE["bg_page"]
    assert LIGHT_PALETTE["bg_sidebar"] != DARK_PALETTE["bg_sidebar"]
    assert LIGHT_PALETTE["bg_card"] != DARK_PALETTE["bg_card"]
    # Dark mode avoids pure black everywhere for key surfaces
    for surface in ("bg_page", "bg_sidebar", "bg_card", "bg_input", "chart_paper_bg"):
        assert DARK_PALETTE[surface].lower() not in {"#000", "#000000"}
    # Neither mode uses Streamlit's default bright red for tags or accents
    for pal in (LIGHT_PALETTE, DARK_PALETTE):
        assert pal["tag_bg"].lower() != "#ff4b4b"
        assert pal["accent"].lower() != "#ff4b4b"
    assert get_theme_palette(DARK_MODE)["plotly_template"] == "plotly_dark"
    assert get_theme_palette(LIGHT_MODE)["plotly_template"] == "plotly_white"


def test_build_theme_css_uses_stable_selectors_and_no_streamlit_red() -> None:
    for mode in (LIGHT_MODE, DARK_MODE):
        css = build_theme_css(mode)
        assert "st-emotion-cache" not in css
        assert "#ff4b4b" not in css.lower()
        assert 'data-baseweb="tag"' in css
        assert 'data-baseweb="popover"' in css
        assert 'data-testid="stSidebar"' in css
        assert 'data-testid="stSegmentedControl"' in css
        assert "@media (max-width: 1280px)" in css
        assert "@media (max-width: 1100px)" in css
        assert "@media (max-width: 768px)" in css
        # High-specificity hero title & selected tag contrast overrides
        assert ".stApp div.dash-header h1.hero-title" in css
        assert 'span[data-baseweb="tag"]' in css

    light_css = build_theme_css(LIGHT_MODE)
    assert "#F6F9FF" in light_css
    assert "#F0F5FC" in light_css
    assert "#102B5C" in light_css
    assert "#DBEAFE" in light_css
    assert "#2563EB" in light_css
    assert "#FFFFFF" in light_css

    # Preserve Dark Mode palette colors unchanged from commit 5bc1f92
    assert DARK_PALETTE["bg_page"] == "#0F172A"
    assert DARK_PALETTE["bg_sidebar"] == "#162033"
    assert DARK_PALETTE["bg_card"] == "#1E293B"
    assert DARK_PALETTE["tag_bg"] == "#1E3A5F"
    assert DARK_PALETTE["tag_text"] == "#E0F2FE"
    assert DARK_PALETTE["accent"] == "#38BDF8"


def test_plotly_fig_and_heatmap_adapt_to_both_modes() -> None:
    fig = go.Figure(
        go.Bar(x=["A", "B"], y=[10, 20], text=["10", "20"], textposition="outside")
    )
    fig.add_vline(x=0, annotation_text="Benchmark")

    light_fig = style_plotly_fig(go.Figure(fig), height=340, theme=LIGHT_MODE)
    dark_fig = style_plotly_fig(go.Figure(fig), height=340, theme=DARK_MODE)

    assert light_fig.layout.paper_bgcolor == LIGHT_PALETTE["chart_paper_bg"]
    assert dark_fig.layout.paper_bgcolor == DARK_PALETTE["chart_paper_bg"]
    assert light_fig.layout.font.color == LIGHT_PALETTE["chart_text"]
    assert dark_fig.layout.font.color == DARK_PALETTE["chart_text"]
    assert light_fig.layout.annotations[0].font.color == LIGHT_PALETTE["chart_text"]
    assert dark_fig.layout.annotations[0].font.color == DARK_PALETTE["chart_text"]
    assert light_fig.data[0].textfont.color == LIGHT_PALETTE["chart_text"]
    assert dark_fig.data[0].textfont.color == DARK_PALETTE["chart_text"]

    assert get_heatmap_colorscale("primary", LIGHT_MODE) != get_heatmap_colorscale("primary", DARK_MODE)
    assert get_heatmap_colorscale("secondary", LIGHT_MODE) != get_heatmap_colorscale("secondary", DARK_MODE)


def test_style_dataframe_for_theme_returns_themed_styler() -> None:
    df = pd.DataFrame({"Region": ["A", "B"], "Delay": [1.5, 2.0]})
    light_html = style_dataframe_for_theme(df, LIGHT_MODE).to_html()
    dark_html = style_dataframe_for_theme(df, DARK_MODE).to_html()

    assert LIGHT_PALETTE["table_row_bg"] in light_html
    assert LIGHT_PALETTE["table_row_alt_bg"] in light_html
    assert DARK_PALETTE["table_row_bg"] in dark_html
    assert DARK_PALETTE["table_row_alt_bg"] in dark_html


@pytest.mark.skipif(not DEFAULT_PROCESSED_DATA_PATH.is_file(), reason="Local cleaned CSV unavailable")
@pytest.mark.parametrize("script_path", ALL_SCRIPTS)
def test_all_pages_render_cleanly_in_light_and_dark_mode(script_path: str) -> None:
    from streamlit.testing.v1 import AppTest

    resolved = str(Path(script_path).resolve())
    at = AppTest.from_file(resolved, default_timeout=45).run()
    assert not at.exception
    assert not at.error
    assert at.session_state[THEME_STATE_KEY] == LIGHT_MODE

    light_charts = [json.loads(e.proto.spec) for e in at.get("plotly_chart")]
    for spec in light_charts:
        assert spec["layout"]["paper_bgcolor"] == LIGHT_PALETTE["chart_paper_bg"]

    # Switch to Dark Mode using session state + rerun (mirrors user click)
    at.session_state[THEME_STATE_KEY] = DARK_MODE
    at.run()
    assert not at.exception
    assert not at.error
    assert at.session_state[THEME_STATE_KEY] == DARK_MODE

    dark_charts = [json.loads(e.proto.spec) for e in at.get("plotly_chart")]
    for spec in dark_charts:
        assert spec["layout"]["paper_bgcolor"] == DARK_PALETTE["chart_paper_bg"]


@pytest.mark.skipif(not DEFAULT_PROCESSED_DATA_PATH.is_file(), reason="Local cleaned CSV unavailable")
def test_theme_and_filters_persist_across_pages_and_reset_preserves_theme() -> None:
    from streamlit.testing.v1 import AppTest

    app_entry = str(Path("frontend/app.py").resolve())

    at = AppTest.from_file(app_entry, default_timeout=45).run()
    assert not at.exception
    assert at.session_state[THEME_STATE_KEY] == LIGHT_MODE

    # Filter to USCA and switch to Dark Mode
    at.sidebar.multiselect[0].set_value(["USCA"]).run()
    at.session_state[THEME_STATE_KEY] = DARK_MODE
    at.run()
    assert at.session_state[THEME_STATE_KEY] == DARK_MODE
    assert at.sidebar.multiselect[0].value == ["USCA"]

    # Switch to Page 1 — verify real page switch + theme + filter persistence
    at.switch_page("pages/1_Delivery_Overview.py").run()
    assert not at.exception
    assert not at.error
    assert any("Delivery Overview" in m.value for m in at.markdown)
    assert at.session_state[THEME_STATE_KEY] == DARK_MODE
    assert at.sidebar.multiselect[0].value == ["USCA"]
    p1_charts = [json.loads(e.proto.spec) for e in at.get("plotly_chart")]
    assert len(p1_charts) == 3
    assert all(s["layout"]["paper_bgcolor"] == DARK_PALETTE["chart_paper_bg"] for s in p1_charts)

    # Switch to Page 2 — verify real page switch + theme + filter persistence
    at.switch_page("pages/2_Delay_Risk_Analysis.py").run()
    assert not at.exception
    assert not at.error
    assert any("Delay Risk Analysis" in m.value for m in at.markdown)
    assert at.session_state[THEME_STATE_KEY] == DARK_MODE
    assert at.sidebar.multiselect[0].value == ["USCA"]
    p2_charts = [json.loads(e.proto.spec) for e in at.get("plotly_chart")]
    assert len(p2_charts) == 5
    assert all(s["layout"]["paper_bgcolor"] == DARK_PALETTE["chart_paper_bg"] for s in p2_charts)

    # Reset All Filters — restores filters WITHOUT resetting Dark Mode
    at.sidebar.button[0].click().run()
    assert not at.exception
    assert len(at.sidebar.multiselect[0].value) == 5
    assert at.session_state[THEME_STATE_KEY] == DARK_MODE

    # Switch to Page 5 — verify zero-delay segment & empty-state in Dark Mode
    at.switch_page("pages/5_Customer_Segment_Analysis.py").run()
    assert not at.exception
    assert not at.error
    assert any("Customer Segment Analysis" in m.value for m in at.markdown)
    at.sidebar.multiselect[1].set_value(["Central Africa"]).run()
    at.sidebar.multiselect[2].set_value(["Same Day"]).run()
    assert not at.exception
    assert not at.error
    assert at.session_state[THEME_STATE_KEY] == DARK_MODE
    p5_charts = [json.loads(e.proto.spec) for e in at.get("plotly_chart")]
    assert len(p5_charts) == 4
    assert all(s["layout"]["paper_bgcolor"] == DARK_PALETTE["chart_paper_bg"] for s in p5_charts)
    chart_json = json.dumps([e.proto.spec for e in at.get("plotly_chart")])
    assert "No delayed records" in chart_json
    assert "avg 0.00d" not in chart_json

    # Empty-state filter check in Dark Mode
    at.sidebar.multiselect[0].set_value([]).run()
    assert not at.exception
    assert not at.error
    assert at.session_state[THEME_STATE_KEY] == DARK_MODE


@pytest.mark.skipif(not DEFAULT_PROCESSED_DATA_PATH.is_file(), reason="Local cleaned CSV unavailable")
def test_cohort_summary_and_all_kpi_cards_have_no_commonmark_code_breaks() -> None:
    """Prevent blank-line / 4-space-indent HTML breaks across Light and Dark modes."""
    from streamlit.testing.v1 import AppTest

    expected_cohort_cards = [
        ("Primary Eligible (COMPLETE)", "59,491", "Used for primary KPIs"),
        ("Non-COMPLETE Non-Canceled", "113,274", "CLOSED, PENDING, PROCESSING, etc."),
        ("Non-Canceled Reference Total", "172,765", "Ref OTD: 42.71%"),
        ("Canceled Records", "7,754", "Excluded from primary KPIs"),
    ]

    for script_path in ALL_SCRIPTS:
        resolved = str(Path(script_path).resolve())
        at = AppTest.from_file(resolved, default_timeout=45).run()
        for mode in (LIGHT_MODE, DARK_MODE):
            if mode == DARK_MODE:
                at.session_state[THEME_STATE_KEY] = DARK_MODE
                at.run()
            assert not at.exception
            assert not at.error

            html_blocks = [
                m.value
                for m in at.markdown
                if "<style>" not in m.value
                and any(
                    marker in m.value
                    for marker in (
                        '<div class="kpi-card"',
                        '<div class="dash-header"',
                        '<div class="note-box"',
                        '<div class="warn-box"',
                        '<div class="insight-box"',
                        '<div class="sidebar-brand"',
                    )
                )
            ]
            assert html_blocks, f"Expected rendered HTML blocks in {script_path} ({mode})"
            for block in html_blocks:
                assert "\n\n" not in block, f"Blank line breaks HTML block in {script_path} ({mode})"
                for line in block.splitlines():
                    assert not line.startswith("    "), f"4-space indent creates code block in {script_path} ({mode}): {line!r}"

            if script_path.endswith("1_Delivery_Overview.py"):
                kpi_cards = [m.value for m in at.markdown if '<div class="kpi-card"' in m.value]
                assert len(kpi_cards) == 10
                cohort_cards = kpi_cards[-4:]
                for card_html, (label, value, desc) in zip(cohort_cards, expected_cohort_cards):
                    assert label in card_html
                    assert f'<div class="kpi-value">{value}</div>' in card_html
                    assert f'<div class="kpi-sub">{desc}</div>' in card_html
                    assert "\n" not in card_html
                    assert "```" not in card_html


def test_compact_html_eliminates_blank_lines_and_indentation() -> None:
    from frontend.dashboard_utils import _compact_html

    raw = """
        <div class="kpi-card">
            <div class="kpi-top">
                <div class="kpi-label">Test</div>

            </div>
            <div class="kpi-value">123</div>
            <div class="kpi-sub">Sub</div>
        </div>
    """
    compact = _compact_html(raw)
    assert "\n" not in compact
    assert "    " not in compact
    assert '<div class="kpi-value">123</div>' in compact
    assert '<div class="kpi-sub">Sub</div>' in compact

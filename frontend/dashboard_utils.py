"""Shared data loading, filtering, styling, and Phase 4 integration helpers.

All KPI calculations delegate directly to ``backend.src.analytics`` so zero
formulas are duplicated in the frontend. Only aggregate metrics and charts are
exposed — customer-level records and PII columns are never displayed.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.src.analytics import (  # noqa: E402
    DEFAULT_MIN_SAMPLE_THRESHOLD,
    build_cohort_reconciliation,
    build_kpi_cohorts,
    calculate_average_delivery_delay,
    calculate_late_delivery_risk_ratio,
    calculate_on_time_delivery_rate,
    generate_group_kpi_tables,
    load_kpi_dataset,
)
from backend.src.data_loader import (  # noqa: E402
    DEFAULT_PROCESSED_DATA_PATH,
    PUBLIC_DATASET_URL_ENV_VAR,
    get_configured_public_dataset_url,
    load_public_dataset,
    validate_dataset_columns,
)
from backend.src.eda import (  # noqa: E402
    CUSTOMER_SEGMENT_ORDER,
    SHIPPING_MODE_ORDER,
)
from frontend.theme_manager import (  # noqa: E402
    DARK_MODE,
    LIGHT_MODE,
    THEME_OPTIONS,
    THEME_STATE_KEY,
    apply_theme,
    get_current_theme,
    get_heatmap_colorscale,
    get_icon_svg,
    get_theme_palette,
    is_dark_mode,
    render_sidebar_theme_switcher,
    set_theme,
    style_dataframe_for_theme,
    style_plotly_fig as _theme_style_plotly_fig,
)

# Default Light Mode palette kept for backward compatibility
COLORS = get_theme_palette(LIGHT_MODE)


def get_active_colors() -> dict[str, str]:
    """Return the active theme palette (Light Mode or Dark Mode)."""
    return get_theme_palette()

PII_AND_SENSITIVE_COLUMNS: frozenset[str] = frozenset(
    {
        "Customer Fname",
        "Customer Lname",
        "Customer Street",
        "Customer City",
        "Customer State",
        "Customer Zipcode",
        "Customer Id",
        "Order Customer Id",
        "Customer Email",
        "Customer Password",
        "Latitude",
        "Longitude",
    }
)

FILTER_STATE_MAP: tuple[tuple[str, str, str], ...] = (
    ("markets", "Market", "dash_markets"),
    ("regions", "Order Region", "dash_regions"),
    ("shipping_modes", "Shipping Mode", "dash_shipping_modes"),
    ("segments", "Customer Segment", "dash_segments"),
)


def fmt_int(value: int | float | None) -> str:
    """Format integer counts cleanly or return ``N/A``."""
    if value is None or pd.isna(value):
        return "N/A"
    return f"{int(value):,}"


def fmt_pct(value: float | None, decimals: int = 2) -> str:
    """Format percentages safely or return ``N/A``."""
    if value is None or pd.isna(value):
        return "N/A"
    return f"{float(value):.{decimals}f}%"


def fmt_days(value: float | None, decimals: int = 2) -> str:
    """Format day quantities safely or return ``N/A``."""
    if value is None or pd.isna(value):
        return "N/A"
    return f"{float(value):.{decimals}f} days"


def fmt_index(value: float | None, decimals: int = 2) -> str:
    """Format index values safely or return ``N/A``."""
    if value is None or pd.isna(value):
        return "N/A"
    return f"{float(value):.{decimals}f}"


def format_total_and_avg_delay_label(
    total_days: float | None,
    avg_days: float | None,
) -> str:
    """Format total positive delay days alongside avg delay without coercing NaN to 0."""
    total_val = 0.0 if (total_days is None or pd.isna(total_days)) else float(total_days)
    if avg_days is None or pd.isna(avg_days):
        return f"{total_val:,.0f}d<br>(No delayed records)"
    return f"{total_val:,.0f}d<br>(avg {float(avg_days):.2f}d)"


def ensure_no_pii_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Validate that an aggregate DataFrame contains zero PII/coordinate columns.

    Raises:
        ValueError: If any restricted column is detected.
    """
    leaked = sorted(set(df.columns).intersection(PII_AND_SENSITIVE_COLUMNS))
    if leaked:
        raise ValueError(
            f"Refusing to expose restricted PII/coordinate columns in dashboard: {leaked}"
        )
    return df


def inject_dashboard_styles(theme: str | None = None) -> dict[str, str]:
    """Apply the active enterprise Light/Dark theme CSS across dashboard pages."""
    return apply_theme(theme)


def _compact_html(markup: str) -> str:
    """Flatten multi-line HTML so CommonMark never creates indented code blocks.

    CommonMark terminates a Type-6 HTML block on any blank line and interprets
    subsequent lines indented by >= 4 spaces as literal ``<pre><code>`` text,
    even when ``unsafe_allow_html=True`` is enabled in ``st.markdown``.
    """
    return " ".join(line.strip() for line in markup.splitlines() if line.strip())


def render_page_header(
    title: str,
    subtitle: str,
    eyebrow: str = "Global Supply Chain Analytics",
) -> None:
    """Render the unified navy-to-blue gradient hero header with crisp white text."""
    p = get_active_colors()
    eyebrow_svg = get_icon_svg("truck")
    html = (
        '<div class="dash-header">'
        f'<div class="hero-eyebrow">{eyebrow_svg}<span>{eyebrow}</span></div>'
        f'<h1 class="hero-title" style="color: {p["banner_text"]} !important; -webkit-text-fill-color: {p["banner_text"]} !important;">{title}</h1>'
        f'<p class="hero-subtitle" style="color: {p["banner_sub"]} !important; -webkit-text-fill-color: {p["banner_sub"]} !important;">{subtitle}</p>'
        "</div>"
    )
    st.markdown(_compact_html(html), unsafe_allow_html=True)


def render_kpi_card(
    label: str,
    value: str,
    subtext: str = "",
    accent: str | None = None,
    icon: str | None = None,
) -> None:
    """Render a clean styled KPI card with semantic accent and optional SVG icon."""
    border_color = accent or get_active_colors()["accent"]
    sub_html = f'<div class="kpi-sub">{subtext}</div>' if subtext else ""
    icon_svg = get_icon_svg(icon) if icon else ""
    icon_html = ""
    if icon_svg:
        badge_bg = (
            f"{border_color}1A"
            if border_color.startswith("#") and len(border_color) == 7
            else "rgba(37, 99, 235, 0.12)"
        )
        icon_html = (
            f'<div class="kpi-icon-badge" style="background: {badge_bg}; color: {border_color};">'
            f"{icon_svg}</div>"
        )
    card_html = (
        f'<div class="kpi-card" style="border-top-color: {border_color};">'
        f'<div class="kpi-top"><div class="kpi-label">{label}</div>{icon_html}</div>'
        f'<div class="kpi-value">{value}</div>'
        f"{sub_html}"
        "</div>"
    )
    st.markdown(_compact_html(card_html), unsafe_allow_html=True)


def render_themed_dataframe(
    df: pd.DataFrame,
    hide_index: bool = True,
    height: int | None = None,
) -> None:
    """Render a sortable ``st.dataframe`` styled for the active Light/Dark theme."""
    styled = style_dataframe_for_theme(df)
    kwargs: dict[str, Any] = {"width": "stretch", "hide_index": hide_index}
    if height is not None:
        kwargs["height"] = height
    st.dataframe(styled, **kwargs)


def render_section_title(text: str, icon: str | None = None) -> None:
    """Render a crisp horizontal-rule section heading with optional SVG icon."""
    icon_svg = get_icon_svg(icon) if icon else ""
    icon_html = f'<span class="section-title-icon">{icon_svg}</span>' if icon_svg else ""
    st.markdown(
        f'<div class="section-title">{icon_html}<span>{text}</span></div>',
        unsafe_allow_html=True,
    )


def render_note(text: str, warning: bool = False) -> None:
    """Render an informational or warning callout box with a crisp SVG icon."""
    css_cls = "warn-box" if warning else "note-box"
    icon_svg = get_icon_svg("alert" if warning else "info")
    html = (
        f'<div class="{css_cls}">'
        f'<span class="callout-icon">{icon_svg}</span>'
        f'<div class="callout-body">{text}</div>'
        "</div>"
    )
    st.markdown(_compact_html(html), unsafe_allow_html=True)


def render_empty_state(message: str, detail: str = "") -> None:
    """Render a friendly empty-state notice without raising errors."""
    detail_text = f"\n\n{detail}" if detail else ""
    st.info(f"**{message}**{detail_text}")


def style_plotly_fig(
    fig: go.Figure,
    height: int = 360,
    theme: str | None = None,
) -> go.Figure:
    """Apply consistent enterprise Light/Dark theme styling to a Plotly figure."""
    return _theme_style_plotly_fig(fig, height=height, theme=theme)


def load_dashboard_dataset_source(
    public_url: str | None = None,
    timeout: int = 30,
) -> tuple[pd.DataFrame, str]:
    """Load the dashboard dataset locally first, else from an unauthenticated public URL.

    Never substitutes synthetic data or uses authentication credentials.
    Returns ``(dataframe, source_mode)`` where ``source_mode`` is ``"local"``
    or ``"public_url"``.
    """
    if DEFAULT_PROCESSED_DATA_PATH.is_file():
        df, _ = load_kpi_dataset()
        validate_dataset_columns(df)
        return df, "local"

    target_url = (public_url or "").strip() or get_configured_public_dataset_url()
    if target_url:
        df = load_public_dataset(target_url, timeout=timeout)
        return df, "public_url"

    raise FileNotFoundError(
        f"Local cleaned dataset not found at 'dataset/processed/{DEFAULT_PROCESSED_DATA_PATH.name}' "
        f"and no {PUBLIC_DATASET_URL_ENV_VAR} is configured."
    )


@st.cache_data(max_entries=1, show_spinner="Loading logistics dataset...")
def load_dashboard_data_cached(public_url: str | None = None) -> tuple[pd.DataFrame, str]:
    """Cache dataset loading (local-first, then public URL) to prevent repeated downloads."""
    return load_dashboard_dataset_source(public_url=public_url)


@st.cache_data(max_entries=1, show_spinner="Loading cleaned logistics dataset...")
def load_cleaned_data_cached() -> tuple[pd.DataFrame, str]:
    """Backward-compatible wrapper returning the cached local cleaned dataset."""
    return load_kpi_dataset()


def get_filter_options(df: pd.DataFrame) -> dict[str, list[str]]:
    """Return sorted multi-select filter options with consistent domain ordering."""
    raw_modes = sorted(df["Shipping Mode"].dropna().astype(str).unique().tolist())
    modes = [m for m in SHIPPING_MODE_ORDER if m in raw_modes] + [
        m for m in raw_modes if m not in SHIPPING_MODE_ORDER
    ]
    raw_segments = sorted(df["Customer Segment"].dropna().astype(str).unique().tolist())
    segments = [s for s in CUSTOMER_SEGMENT_ORDER if s in raw_segments] + [
        s for s in raw_segments if s not in CUSTOMER_SEGMENT_ORDER
    ]
    return {
        "markets": sorted(df["Market"].dropna().astype(str).unique().tolist()),
        "regions": sorted(df["Order Region"].dropna().astype(str).unique().tolist()),
        "shipping_modes": modes,
        "segments": segments,
    }


def apply_dashboard_filters(
    df: pd.DataFrame,
    markets: list[str] | None = None,
    regions: list[str] | None = None,
    shipping_modes: list[str] | None = None,
    segments: list[str] | None = None,
) -> pd.DataFrame:
    """Filter the source DataFrame by the four shared sidebar dimensions.

    Passing ``None`` keeps all values for that dimension; passing an empty list
    returns an empty DataFrame preserving schema.
    """
    mask = pd.Series(True, index=df.index)
    if markets is not None:
        mask &= df["Market"].isin(markets)
    if regions is not None:
        mask &= df["Order Region"].isin(regions)
    if shipping_modes is not None:
        mask &= df["Shipping Mode"].isin(shipping_modes)
    if segments is not None:
        mask &= df["Customer Segment"].isin(segments)
    return df.loc[mask].copy()


def _is_subset_filtered(
    selected: dict[str, list[str]],
    options: dict[str, list[str]],
) -> bool:
    """Return True when any sidebar filter narrows the full option set."""
    return any(set(selected[key]) != set(options[key]) for key in options)


def compute_dashboard_bundle(
    filtered_df: pd.DataFrame,
    min_region_sample: int = DEFAULT_MIN_SAMPLE_THRESHOLD,
    is_filtered: bool = False,
) -> dict[str, Any]:
    """Build cohorts and compute all KPIs purely via ``backend.src.analytics``.

    Handles empty filtered frames and empty primary cohorts gracefully without
    raising errors or showing misleading zero KPIs.
    """
    total_filtered = len(filtered_df)
    if total_filtered == 0:
        return {
            "is_empty_filter": True,
            "is_empty_eligible": True,
            "is_filtered": is_filtered,
            "total_filtered_records": 0,
            "non_canceled_count": 0,
            "canceled_count": 0,
            "cancellation_rate_pct": None,
            "non_complete_non_canceled_count": 0,
            "eligible_count": 0,
            "cohorts": None,
            "reconciliation_df": pd.DataFrame(),
            "otd": calculate_on_time_delivery_rate(
                pd.DataFrame(columns=["duration_diff"])
            ),
            "delay": calculate_average_delivery_delay(
                pd.DataFrame(columns=["duration_diff"])
            ),
            "risk": calculate_late_delivery_risk_ratio(
                pd.DataFrame(columns=["Late_delivery_risk", "duration_diff"])
            ),
            "otd_nc_ref": None,
            "delay_nc_ref": None,
            "risk_nc_ref": None,
            "group_tables": {},
            "global_max_positive_delay_days": None,
            "overall_cohort_delay_rate_pct": None,
        }

    cohorts = build_kpi_cohorts(filtered_df)
    all_df = cohorts["all_df"]
    eligible_df = cohorts["eligible_df"]
    nc_df = cohorts["non_canceled_df"]
    canceled_df = cohorts["canceled_df"]

    reconciliation_df = build_cohort_reconciliation(all_df)
    group_tables = generate_group_kpi_tables(cohorts, min_region_sample=min_region_sample)

    otd = calculate_on_time_delivery_rate(eligible_df)
    delay = calculate_average_delivery_delay(eligible_df)
    risk = calculate_late_delivery_risk_ratio(eligible_df)

    otd_nc_ref = calculate_on_time_delivery_rate(
        nc_df, cohort_label="Non-Canceled Records (Reference)"
    )
    delay_nc_ref = calculate_average_delivery_delay(
        nc_df, cohort_label="Non-Canceled Records (Reference)"
    )
    risk_nc_ref = calculate_late_delivery_risk_ratio(
        nc_df, cohort_label="Non-Canceled Records (Reference)"
    )

    total_n = len(all_df)
    canceled_n = len(canceled_df)
    nc_n = len(nc_df)
    elig_n = len(eligible_df)
    cancellation_rate = (
        round((canceled_n / total_n) * 100.0, 4) if total_n > 0 else None
    )

    return {
        "is_empty_filter": False,
        "is_empty_eligible": elig_n == 0,
        "is_filtered": is_filtered,
        "total_filtered_records": total_n,
        "non_canceled_count": nc_n,
        "canceled_count": canceled_n,
        "cancellation_rate_pct": cancellation_rate,
        "non_complete_non_canceled_count": nc_n - elig_n,
        "eligible_count": elig_n,
        "cohorts": cohorts,
        "reconciliation_df": reconciliation_df,
        "otd": otd,
        "delay": delay,
        "risk": risk,
        "otd_nc_ref": otd_nc_ref,
        "delay_nc_ref": delay_nc_ref,
        "risk_nc_ref": risk_nc_ref,
        "group_tables": group_tables,
        "global_max_positive_delay_days": delay["max_positive_delay_days"],
        "overall_cohort_delay_rate_pct": otd["delayed_rate_pct"],
    }


def _init_filter_state(options: dict[str, list[str]]) -> None:
    """Initialize persistent filter selections once per session."""
    for key, _, state_key in FILTER_STATE_MAP:
        if state_key not in st.session_state:
            st.session_state[state_key] = list(options[key])


def render_sidebar_filters(df: pd.DataFrame) -> tuple[dict[str, list[str]], dict[str, list[str]]]:
    """Render shared multi-select sidebar filters persisted across all pages."""
    options = get_filter_options(df)
    _init_filter_state(options)

    with st.sidebar:
        st.markdown("### Dashboard Filters")
        st.caption("Selections apply across all five pages and recalculate Phase 4 KPIs dynamically.")

        if st.button("Reset All Filters", width="stretch"):
            for key, _, state_key in FILTER_STATE_MAP:
                st.session_state[state_key] = list(options[key])
            st.rerun()

        selected: dict[str, list[str]] = {}
        for key, label, state_key in FILTER_STATE_MAP:
            widget_key = f"_widget_{state_key}"
            valid_default = [v for v in st.session_state[state_key] if v in options[key]]
            st.session_state[widget_key] = valid_default

            def _sync(wk: str = widget_key, sk: str = state_key) -> None:
                st.session_state[sk] = list(st.session_state[wk])

            chosen = st.multiselect(
                label,
                options=options[key],
                key=widget_key,
                on_change=_sync,
                help=f"Select one or more {label} values.",
            )
            selected[key] = list(chosen)

        st.markdown("---")
        is_filtered = _is_subset_filtered(selected, options)
        if is_filtered:
            st.caption("🔵 **Filtered view active** — KPI-4 normalizer & KPI-5 benchmark reflect filtered data.")
        else:
            st.caption("🟢 **Full dataset view** — Matches approved Phase 4 baseline.")

        st.caption(
            "**Unit:** Record-level indicators (no verified Shipment/Order ID).\n\n"
            "**Privacy:** Aggregate metrics only; no customer PII displayed."
        )

    return selected, options


def load_and_prepare_page(
    page_title: str,
    page_icon: str,
    header_title: str,
    header_subtitle: str,
) -> dict[str, Any] | None:
    """Shared bootstrap executed at the top of every dashboard page."""
    st.set_page_config(
        page_title=page_title,
        page_icon=page_icon,
        layout="wide",
        initial_sidebar_state="expanded",
    )
    active_theme = render_sidebar_theme_switcher()
    palette = inject_dashboard_styles(active_theme)
    render_page_header(header_title, header_subtitle)

    try:
        raw_df, data_source = load_dashboard_data_cached()
    except FileNotFoundError:
        st.error(
            "Dataset unavailable: local `dataset/processed/cleaned_logistics.csv` "
            f"was not found and `{PUBLIC_DATASET_URL_ENV_VAR}` is not configured."
        )
        st.info(
            "For local use, run `python -m backend.src.data_cleaning`. "
            f"For cloud hosting, set `{PUBLIC_DATASET_URL_ENV_VAR}` to a verified "
            "unauthenticated direct-download CSV URL."
        )
        return None
    except (RuntimeError, ValueError) as exc:
        st.error(f"Unable to load or validate the logistics dataset: {exc}")
        st.info("Verify the public dataset URL is reachable and matches the required 10-column schema.")
        return None
    except Exception:
        st.error("Unable to load the cleaned logistics dataset due to an unexpected format issue.")
        st.info("Verify `dataset/processed/cleaned_logistics.csv` matches the Phase 2 schema.")
        return None

    selected, options = render_sidebar_filters(raw_df)
    is_filtered = _is_subset_filtered(selected, options)

    try:
        filtered_df = apply_dashboard_filters(
            raw_df,
            markets=selected["markets"],
            regions=selected["regions"],
            shipping_modes=selected["shipping_modes"],
            segments=selected["segments"],
        )
        bundle = compute_dashboard_bundle(
            filtered_df,
            min_region_sample=DEFAULT_MIN_SAMPLE_THRESHOLD,
            is_filtered=is_filtered,
        )
    except Exception:
        st.error("Unable to compute KPIs for the current dataset schema or filter selection.")
        st.info("Ensure all required Phase 4 columns and valid binary risk values are present.")
        return None

    bundle["selected_filters"] = selected
    bundle["data_source"] = data_source
    bundle["filter_options"] = options
    bundle["theme_mode"] = active_theme
    bundle["palette"] = palette

    if is_filtered and not bundle["is_empty_filter"]:
        render_note(
            "<strong>Filtered Cohort Notice:</strong> KPIs, cohort counts, "
            "KPI-4's global maximum positive delay normalizer "
            f"(<code>{fmt_days(bundle['global_max_positive_delay_days'], 1)}</code>), and "
            "KPI-5's overall cohort delay-rate benchmark "
            f"(<code>{fmt_pct(bundle['overall_cohort_delay_rate_pct'], 2)}</code>) are "
            "recalculated dynamically within the currently filtered primary cohort."
        )

    return bundle

"""Streamlit dashboard entry point (Phase 5).

Provides an executive landing page with project context, baseline KPI snapshot,
and navigation guide across the five interactive analytics pages.
"""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from frontend.dashboard_utils import (  # noqa: E402
    fmt_days,
    fmt_index,
    fmt_int,
    fmt_pct,
    load_and_prepare_page,
    render_empty_state,
    render_kpi_card,
    render_note,
    render_section_title,
)


def main() -> None:
    """Render the executive landing page."""
    bundle = load_and_prepare_page(
        page_title="Logistics Delivery Analytics",
        page_icon="📦",
        header_title=(
            "Delivery Performance, Delay Risk, and Logistics Efficiency Analysis"
        ),
        header_subtitle=(
            "Global Supply Chain Operations  |  Phase 5 Interactive Analytics Dashboard  |  Developer: Nitin"
        ),
    )
    if bundle is None:
        return

    render_note(
        "<strong>Cohort &amp; Privacy Methodology:</strong> Primary KPIs use "
        "<strong>record-level</strong> indicators within the <code>COMPLETE</code> and "
        "non-canceled cohort (valid finite durations). No verified unique Shipment ID or "
        "Order ID exists in this dataset. Supporting non-canceled reference metrics and "
        "canceled records are tracked separately. Only aggregate data is shown — zero "
        "customer-level PII or coordinates are displayed."
    )

    p = bundle["palette"]
    render_section_title("Executive KPI Snapshot (Current Filter Selection)", icon="chart")
    if bundle["is_empty_filter"] or bundle["is_empty_eligible"]:
        render_empty_state(
            "No primary eligible records match the selected filters.",
            "Adjust or reset the sidebar filters to view delivery performance KPIs.",
        )
    else:
        otd = bundle["otd"]
        delay = bundle["delay"]
        risk = bundle["risk"]
        ship_df = bundle["group_tables"]["shipping_mode"]
        reg_df = bundle["group_tables"]["regional"]

        ship_valid = ship_df["shipping_mode_efficiency_index"].dropna()
        reg_valid = reg_df["regional_delay_index"].dropna()
        ship_range = (
            f"{fmt_index(ship_valid.min(), 4)}–{fmt_index(ship_valid.max(), 4)}"
            if not ship_valid.empty
            else "N/A"
        )
        reg_range = (
            f"{fmt_index(reg_valid.min(), 4)}–{fmt_index(reg_valid.max(), 4)}"
            if not reg_valid.empty
            else "N/A"
        )

        c1, c2, c3, c4 = st.columns(4)
        with c1:
            render_kpi_card(
                "Primary Eligible Records",
                fmt_int(bundle["eligible_count"]),
                f"of {fmt_int(bundle['total_filtered_records'])} filtered records (COMPLETE &amp; non-canceled)",
                p["navy"],
                icon="package",
            )
        with c2:
            render_kpi_card(
                "On-Time Delivery Rate",
                fmt_pct(otd["on_time_delivery_rate_pct"], 4),
                f"{fmt_int(otd['on_time_or_early_count'])} / {fmt_int(otd['denominator'])} (Early + Exact On Time)",
                p["on_time"],
                icon="check",
            )
        with c3:
            render_kpi_card(
                "Avg Positive Delivery Delay",
                fmt_days(delay["avg_positive_delay_days"], 4),
                f"Delayed records only (n={fmt_int(delay['delayed_records_count'])})",
                p["actual"],
                icon="clock",
            )
        with c4:
            render_kpi_card(
                "Late Delivery Risk Ratio",
                fmt_pct(risk["late_delivery_risk_ratio_pct"], 4),
                f"{fmt_int(risk['numerator_risk_1'])} / {fmt_int(risk['denominator'])} (source-supplied flag)",
                p["delayed"],
                icon="alert",
            )

        c5, c6, c7 = st.columns(3)
        with c5:
            render_kpi_card(
                "Shipping Mode Efficiency Range",
                ship_range,
                f"Project-defined index (0–100; global max delay={fmt_days(bundle['global_max_positive_delay_days'], 1)})",
                p["blue"],
                icon="gauge",
            )
        with c6:
            render_kpi_card(
                "Regional Delay Index Range",
                reg_range,
                f"100 = filtered cohort delay rate ({fmt_pct(bundle['overall_cohort_delay_rate_pct'], 2)})",
                p["blue"],
                icon="globe",
            )
        with c7:
            render_kpi_card(
                "Cancellation Rate (All Records)",
                fmt_pct(bundle["cancellation_rate_pct"], 2),
                f"{fmt_int(bundle['canceled_count'])} / {fmt_int(bundle['total_filtered_records'])} filtered records",
                p["canceled"],
                icon="ban",
            )

    render_section_title("Dashboard Pages", icon="layers")
    row1 = st.columns(3)
    cards = [
        (
            "1. Delivery Overview",
            "Executive KPI cards, duration classification, Delivery Status breakdown, actual vs scheduled comparison, cohort reconciliation, and operational highlights.",
        ),
        (
            "2. Delay Risk Analysis",
            "Duration-difference distribution, positive-delay magnitude, and source Late_delivery_risk vs duration-based consistency heatmap.",
        ),
        (
            "3. Shipping Mode Comparison",
            "Side-by-side comparison of First Class, Second Class, Standard Class, and Same Day across delay rate, Efficiency Index, avg positive delay, and cancellation rate.",
        ),
        (
            "4. Regional Analysis",
            "Order Region delayed-rate ranking, Regional Delay Index vs benchmark 100, sortable aggregate table, and LOW_VOLUME warnings.",
        ),
        (
            "5. Customer Segment Analysis",
            "Consumer, Corporate, and Home Office performance breakdown across durations, Delay Index, positive delay burden, and cancellation rate.",
        ),
    ]
    for col, (title, desc) in zip(row1, cards[:3]):
        with col:
            st.markdown(
                f'<div class="nav-card"><h4>{title}</h4><p>{desc}</p></div>',
                unsafe_allow_html=True,
            )
    row2 = st.columns(2)
    for col, (title, desc) in zip(row2, cards[3:]):
        with col:
            st.markdown(
                f'<div class="nav-card"><h4>{title}</h4><p>{desc}</p></div>',
                unsafe_allow_html=True,
            )

    st.caption(
        "Use the left sidebar to navigate between pages. Sidebar filters persist across all five views."
    )


if __name__ == "__main__":
    main()

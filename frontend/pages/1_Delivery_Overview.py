"""Page 1 — Delivery Overview (Executive Dashboard)."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.src.eda import DELIVERY_STATUS_ORDER  # noqa: E402
from frontend.dashboard_utils import (  # noqa: E402
    ensure_no_pii_columns,
    fmt_days,
    fmt_int,
    fmt_pct,
    load_and_prepare_page,
    render_empty_state,
    render_kpi_card,
    render_note,
    render_section_title,
    render_themed_dataframe,
    style_plotly_fig,
)


def main() -> None:
    """Render Page 1: Executive Delivery Overview."""
    bundle = load_and_prepare_page(
        page_title="Delivery Overview",
        page_icon="🚚",
        header_title="Delivery Overview",
        header_subtitle=(
            "Executive record-level KPIs, duration distributions, and cohort reconciliation "
            "(Primary Cohort: COMPLETE & Non-Canceled)"
        ),
    )
    if bundle is None:
        return

    if bundle["is_empty_filter"]:
        render_empty_state(
            "No records match the selected sidebar filters.",
            "Reset or widen Market, Order Region, Shipping Mode, or Customer Segment filters.",
        )
        return

    if bundle["is_empty_eligible"]:
        render_empty_state(
            "No COMPLETE, non-canceled records exist in the selected filter combination.",
            f"Filtered records found: {fmt_int(bundle['total_filtered_records'])} "
            f"(Canceled: {fmt_int(bundle['canceled_count'])}, "
            f"Non-COMPLETE non-canceled: {fmt_int(bundle['non_complete_non_canceled_count'])}).",
        )
        return

    p = bundle["palette"]
    otd = bundle["otd"]
    delay = bundle["delay"]
    risk = bundle["risk"]
    cohorts = bundle["cohorts"]
    elig_df = cohorts["eligible_df"]
    all_df = cohorts["all_df"]

    # KPI Cards
    render_section_title("Primary Executive KPIs", icon="chart")
    r1 = st.columns(3)
    with r1[0]:
        render_kpi_card(
            "Primary Eligible Records",
            fmt_int(bundle["eligible_count"]),
            f"COMPLETE &amp; non-canceled ({fmt_pct(bundle['eligible_count'] / bundle['total_filtered_records'] * 100, 2)} of {fmt_int(bundle['total_filtered_records'])})",
            p["navy"],
            icon="package",
        )
    with r1[1]:
        render_kpi_card(
            "On-Time Delivery Rate",
            fmt_pct(otd["on_time_delivery_rate_pct"], 4),
            f"{fmt_int(otd['on_time_or_early_count'])} / {fmt_int(otd['denominator'])} (Early + Exact On Time)",
            p["on_time"],
            icon="check",
        )
    with r1[2]:
        render_kpi_card(
            "Delayed Record Rate",
            fmt_pct(otd["delayed_rate_pct"], 4),
            f"{fmt_int(otd['delayed_count'])} / {fmt_int(otd['denominator'])} (duration_diff &gt; 0)",
            p["delayed"],
            icon="alert",
        )

    r2 = st.columns(3)
    with r2[0]:
        render_kpi_card(
            "Average Positive Delay",
            fmt_days(delay["avg_positive_delay_days"], 4),
            f"Delayed records only ({fmt_int(delay['delayed_records_count'])}) | Median: {fmt_days(delay['median_positive_delay_days'], 1)}",
            p["actual"],
            icon="clock",
        )
    with r2[1]:
        render_kpi_card(
            "Late Delivery Risk Ratio",
            fmt_pct(risk["late_delivery_risk_ratio_pct"], 4),
            f"{fmt_int(risk['numerator_risk_1'])} / {fmt_int(risk['denominator'])} (source-supplied flag, not predictive)",
            p["blue"],
            icon="gauge",
        )
    with r2[2]:
        render_kpi_card(
            "Cancellation Rate",
            fmt_pct(bundle["cancellation_rate_pct"], 2),
            f"{fmt_int(bundle['canceled_count'])} / {fmt_int(bundle['total_filtered_records'])} (all filtered records denom)",
            p["canceled"],
            icon="ban",
        )

    # Row 1 charts: Duration classification & Delivery Status
    render_section_title("Delivery Distributions", icon="layers")
    col_l, col_r = st.columns(2)

    with col_l:
        cats = ["Early", "On Time", "Delayed"]
        counts = [otd["early_count"], otd["on_time_exact_count"], otd["delayed_count"]]
        pcts = [otd["early_pct"], otd["on_time_exact_pct"], otd["delayed_rate_pct"]]
        fig_dur = go.Figure(
            go.Bar(
                x=cats,
                y=counts,
                marker_color=[p["early"], p["on_time"], p["delayed"]],
                text=[f"{c:,}<br>({p:.2f}%)" for c, p in zip(counts, pcts)],
                textposition="outside",
                hovertemplate="<b>%{x}</b><br>Records: %{y:,}<extra></extra>",
            )
        )
        fig_dur.update_yaxes(title="Eligible Records", rangemode="tozero")
        fig_dur.update_layout(
            title=f"Early vs Exact On-Time vs Delayed (Primary Cohort, n={otd['denominator']:,})",
            yaxis=dict(range=[0, max(counts) * 1.24]),
            showlegend=False,
        )
        st.plotly_chart(style_plotly_fig(fig_dur, height=360), width="stretch")

    with col_r:
        status_counts = [int((all_df["Delivery Status"] == s).sum()) for s in DELIVERY_STATUS_ORDER]
        tot_n = len(all_df)
        fig_st = go.Figure(
            go.Bar(
                y=DELIVERY_STATUS_ORDER,
                x=status_counts,
                orientation="h",
                marker_color=[p["early"], p["on_time"], p["delayed"], p["canceled"]],
                text=[f"{c:,} ({c / tot_n * 100:.1f}%)" for c in status_counts],
                textposition="outside",
                hovertemplate="<b>%{y}</b><br>Records: %{x:,}<extra></extra>",
            )
        )
        fig_st.update_yaxes(autorange="reversed")
        fig_st.update_xaxes(title="Number of Records", range=[0, max(status_counts) * 1.28])
        fig_st.update_layout(
            title=f"Delivery Status Distribution (All Filtered Records, n={tot_n:,})",
            showlegend=False,
        )
        st.plotly_chart(style_plotly_fig(fig_st, height=360), width="stretch")

    # Actual vs Scheduled Duration comparison
    render_section_title("Actual vs Scheduled Shipping Duration (Primary Cohort)", icon="clock")
    day_values = sorted(
        set(elig_df["Days for shipping (real)"].unique()).union(
            set(elig_df["Days for shipment (scheduled)"].unique())
        )
    )
    act_counts = [int((elig_df["Days for shipping (real)"] == d).sum()) for d in day_values]
    sch_counts = [int((elig_df["Days for shipment (scheduled)"] == d).sum()) for d in day_values]
    fig_cmp = go.Figure(
        data=[
            go.Bar(
                name=f"Actual Days (mean={elig_df['Days for shipping (real)'].mean():.2f}d)",
                x=[f"{int(d)}d" for d in day_values],
                y=act_counts,
                marker_color=p["actual"],
            ),
            go.Bar(
                name=f"Scheduled Days (mean={elig_df['Days for shipment (scheduled)'].mean():.2f}d)",
                x=[f"{int(d)}d" for d in day_values],
                y=sch_counts,
                marker_color=p["scheduled"],
            ),
        ]
    )
    fig_cmp.update_layout(
        barmode="group",
        title=f"Actual vs Scheduled Shipping Days (Primary Eligible Cohort, n={len(elig_df):,})",
        xaxis_title="Shipping Duration (Days)",
        yaxis_title="Eligible Records",
    )
    st.plotly_chart(style_plotly_fig(fig_cmp, height=360), width="stretch")

    # Cohort summary and reconciliation
    render_section_title("Cohort Summary & Reconciliation", icon="package")
    cc1, cc2, cc3, cc4 = st.columns(4)
    with cc1:
        render_kpi_card(
            "Primary Eligible (COMPLETE)",
            fmt_int(bundle["eligible_count"]),
            "Used for primary KPIs",
            p["navy"],
        )
    with cc2:
        render_kpi_card(
            "Non-COMPLETE Non-Canceled",
            fmt_int(bundle["non_complete_non_canceled_count"]),
            "CLOSED, PENDING, PROCESSING, etc.",
            p["sky"],
        )
    with cc3:
        render_kpi_card(
            "Non-Canceled Reference Total",
            fmt_int(bundle["non_canceled_count"]),
            f"Ref OTD: {fmt_pct(bundle['otd_nc_ref']['on_time_delivery_rate_pct'], 2)}",
            p["blue"],
        )
    with cc4:
        render_kpi_card(
            "Canceled Records",
            fmt_int(bundle["canceled_count"]),
            "Excluded from primary KPIs",
            p["canceled"],
        )

    recon_display = ensure_no_pii_columns(bundle["reconciliation_df"]).rename(
        columns={
            "order_status": "Order Status",
            "delivery_status": "Delivery Status",
            "record_count": "Records",
            "primary_eligible_record_count": "Primary Eligible",
            "invalid_duration_excluded_count": "Invalid Duration Excl.",
            "pct_of_all_records": "% of Filtered Records",
            "cohort_classification": "Cohort Classification",
            "included_in_primary_kpi_cohort": "In Primary Cohort",
        }
    )
    with st.expander("View Full Order Status × Delivery Status Reconciliation Table", expanded=False):
        render_themed_dataframe(recon_display, hide_index=True)

    # Compact operational insights (strictly computed from live bundle)
    render_section_title("Operational Highlights (Computed Dynamically)", icon="info")
    ship_df = bundle["group_tables"]["shipping_mode"]
    top_eff = ship_df.dropna(subset=["shipping_mode_efficiency_index"]).sort_values(
        "shipping_mode_efficiency_index", ascending=False
    )
    reg_df = bundle["group_tables"]["regional"].dropna(subset=["regional_delay_index"])

    bullets = [
        f"<strong>{fmt_pct(otd['delayed_rate_pct'], 2)}</strong> of primary eligible records "
        f"({fmt_int(otd['delayed_count'])} / {fmt_int(otd['denominator'])}) exceeded their "
        f"scheduled shipping duration, with an average positive delay of "
        f"<strong>{fmt_days(delay['avg_positive_delay_days'], 2)}</strong> "
        f"(overall signed mean difference: {fmt_days(delay['overall_mean_signed_duration_diff_days'], 2)}).",
        f"<strong>Late Delivery Risk Ratio ({fmt_pct(risk['late_delivery_risk_ratio_pct'], 2)})</strong> "
        f"matches duration-based delayed status with <strong>{fmt_int(risk['risk_vs_duration_disagreements'])}</strong> "
        "disagreements inside the primary eligible cohort (source-supplied flag, not an independent prediction).",
    ]
    if not top_eff.empty:
        best_m = top_eff.iloc[0]
        worst_m = top_eff.iloc[-1]
        bullets.append(
            f"Shipping Mode Efficiency Index ranges from <strong>{worst_m['shipping_mode_efficiency_index']:.2f}</strong> "
            f"({worst_m['Shipping Mode']}) to <strong>{best_m['shipping_mode_efficiency_index']:.2f}</strong> "
            f"({best_m['Shipping Mode']})."
        )
    if not reg_df.empty:
        hi_r = reg_df.iloc[0]
        lo_r = reg_df.iloc[-1]
        bullets.append(
            f"Across active regions, Regional Delay Index ranges from <strong>{lo_r['regional_delay_index']:.2f}</strong> "
            f"({lo_r['Order Region']}, n={int(lo_r['eligible_records']):,}) to "
            f"<strong>{hi_r['regional_delay_index']:.2f}</strong> ({hi_r['Order Region']}, n={int(hi_r['eligible_records']):,})."
        )

    st.markdown(
        '<div class="insight-box"><ul style="margin: 0; padding-left: 1.2rem;">'
        + "".join(f"<li style='margin-bottom:0.35rem;'>{b}</li>" for b in bullets)
        + "</ul></div>",
        unsafe_allow_html=True,
    )

    render_note(
        "<strong>Methodology Reminder:</strong> All primary metrics are record-level "
        "indicators for the <code>COMPLETE</code> and non-canceled cohort. No verified "
        "unique Shipment ID or Order ID exists; no date/time-series fields exist."
    )


if __name__ == "__main__":
    main()

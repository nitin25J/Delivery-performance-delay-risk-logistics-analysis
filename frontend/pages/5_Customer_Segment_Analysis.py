"""Page 5 — Customer Segment Analysis."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from frontend.dashboard_utils import (  # noqa: E402
    ensure_no_pii_columns,
    fmt_days,
    fmt_index,
    fmt_int,
    fmt_pct,
    format_total_and_avg_delay_label,
    load_and_prepare_page,
    render_empty_state,
    render_kpi_card,
    render_note,
    render_section_title,
    render_themed_dataframe,
    style_plotly_fig,
)


def main() -> None:
    """Render Page 5: Customer Segment Analysis."""
    bundle = load_and_prepare_page(
        page_title="Customer Segment Analysis",
        page_icon="👥",
        header_title="Customer Segment Analysis",
        header_subtitle=(
            "Performance comparison across Consumer, Corporate, and Home Office segments "
            "(Aggregate metrics only; no customer PII)"
        ),
    )
    if bundle is None:
        return

    render_note(
        "<strong>Denominator Note:</strong> Primary metrics (Early %, Exact On-Time %, "
        "Delayed %, Avg Positive Delay, Total Positive Delay Days, and Delay Index) use "
        "<strong><code>COMPLETE</code> and non-canceled records</strong> per segment. "
        "Cancellation percentages use <strong>all filtered records</strong> in that segment."
    )

    if bundle["is_empty_filter"] or bundle["is_empty_eligible"]:
        render_empty_state(
            "No primary eligible records match the selected filters.",
            "Adjust or reset the sidebar filters to compare customer segments.",
        )
        return

    seg_df = ensure_no_pii_columns(bundle["group_tables"]["customer_segment"].copy())
    valid_seg = seg_df[seg_df["eligible_records"] > 0].copy()
    if valid_seg.empty:
        render_empty_state("No customer segments have eligible records under the current filters.")
        return

    p = bundle["palette"]
    render_section_title("Segment KPI Cards (Primary Cohort)", icon="users")
    cols = st.columns(len(valid_seg))
    for col, (_, row) in zip(cols, valid_seg.iterrows()):
        with col:
            render_kpi_card(
                f"{row['Customer Segment']} Segment",
                fmt_pct(row["delayed_rate_pct_eligible"], 2),
                f"Delayed | Eligible: {fmt_int(row['eligible_records'])} | "
                f"Index: {fmt_index(row['delay_index'], 2)} | "
                f"Avg Delay: {fmt_days(row['avg_positive_delay_days_eligible'], 2)}",
                p["navy"],
                icon="users",
            )

    render_section_title("Segment Performance Comparisons", icon="chart")
    r1_l, r1_r = st.columns(2)

    segments = valid_seg["Customer Segment"].tolist()
    early_pct = (valid_seg["early_eligible"] / valid_seg["eligible_records"] * 100.0).tolist()
    ontime_pct = (
        valid_seg["on_time_exact_eligible"] / valid_seg["eligible_records"] * 100.0
    ).tolist()
    delayed_pct = valid_seg["delayed_rate_pct_eligible"].tolist()

    with r1_l:
        fig_stack = go.Figure(
            data=[
                go.Bar(name="Early", x=segments, y=early_pct, marker_color=p["early"],
                       text=[f"{v:.1f}%" for v in early_pct], textposition="inside"),
                go.Bar(name="Exact On Time", x=segments, y=ontime_pct, marker_color=p["on_time"],
                       text=[f"{v:.1f}%" for v in ontime_pct], textposition="inside"),
                go.Bar(name="Delayed", x=segments, y=delayed_pct, marker_color=p["delayed"],
                       text=[f"{v:.1f}%" for v in delayed_pct], textposition="inside"),
            ]
        )
        fig_stack.update_layout(
            barmode="stack",
            title="Duration Breakdown (%) by Segment (Eligible Cohort)",
            yaxis=dict(title="Percentage (%)", range=[0, 100]),
        )
        st.plotly_chart(style_plotly_fig(fig_stack, height=360), width="stretch")

    with r1_r:
        delay_idx_series = valid_seg["delay_index"]
        fig_idx = go.Figure(
            go.Bar(
                x=segments,
                y=delay_idx_series.where(delay_idx_series.notna(), None),
                marker_color=[
                    p["neutral"]
                    if pd.isna(v)
                    else (p["delayed"] if v > 100 else p["on_time"])
                    for v in delay_idx_series
                ],
                text=[
                    f"{v:.2f}" if pd.notna(v) else "N/A"
                    for v in delay_idx_series
                ],
                textposition="outside",
            )
        )
        fig_idx.add_hline(
            y=100,
            line_dash="dash",
            line_color=p["chart_ref_line"],
            annotation_text="Cohort Avg = 100",
            annotation_position="top right",
        )
        max_idx = delay_idx_series.dropna().max() if delay_idx_series.notna().any() else 100
        fig_idx.update_layout(
            title="Segment Delay Index (100 = Filtered Cohort Avg)",
            yaxis=dict(title="Delay Index", range=[0, max(max_idx, 105) * 1.18]),
            showlegend=False,
        )
        st.plotly_chart(style_plotly_fig(fig_idx, height=360), width="stretch")

    r2_l, r2_r = st.columns(2)

    with r2_l:
        fig_tot = go.Figure(
            go.Bar(
                x=segments,
                y=valid_seg["total_positive_delay_days_eligible"],
                marker_color=p["actual"],
                text=[
                    format_total_and_avg_delay_label(v, a)
                    for v, a in zip(
                        valid_seg["total_positive_delay_days_eligible"],
                        valid_seg["avg_positive_delay_days_eligible"],
                    )
                ],
                textposition="outside",
            )
        )
        fig_tot.update_layout(
            title="Total Positive Delay Days by Segment (Eligible Cohort)",
            yaxis=dict(
                title="Total Positive Delay Days",
                range=[0, max(valid_seg["total_positive_delay_days_eligible"].max(), 1.0) * 1.25],
            ),
            showlegend=False,
        )
        st.plotly_chart(style_plotly_fig(fig_tot, height=350), width="stretch")

    with r2_r:
        fig_can = go.Figure(
            go.Bar(
                x=seg_df["Customer Segment"],
                y=seg_df["canceled_pct_of_total"],
                marker_color=p["canceled"],
                text=[
                    f"{r['canceled_pct_of_total']:.2f}%<br>({int(r['canceled_records']):,} / {int(r['total_records']):,})"
                    for _, r in seg_df.iterrows()
                ],
                textposition="outside",
            )
        )
        fig_can.update_layout(
            title="Cancellation % by Segment (All Segment Records Denom)",
            yaxis=dict(
                title="Cancellation (%)",
                range=[0, max(seg_df["canceled_pct_of_total"].max(), 1.0) * 1.32],
            ),
            showlegend=False,
        )
        st.plotly_chart(style_plotly_fig(fig_can, height=350), width="stretch")

    render_section_title("Customer Segment Aggregate KPI Table", icon="layers")
    seg_table = seg_df.copy()
    seg_table["early_pct_eligible"] = (
        seg_table["early_eligible"] / seg_table["eligible_records"].replace(0, float("nan")) * 100.0
    ).round(4)
    seg_table["on_time_exact_pct_eligible"] = (
        seg_table["on_time_exact_eligible"]
        / seg_table["eligible_records"].replace(0, float("nan"))
        * 100.0
    ).round(4)
    display_cols = [
        "Customer Segment",
        "eligible_records",
        "early_pct_eligible",
        "on_time_exact_pct_eligible",
        "delayed_rate_pct_eligible",
        "avg_positive_delay_days_eligible",
        "total_positive_delay_days_eligible",
        "delay_index",
        "total_records",
        "canceled_records",
        "canceled_pct_of_total",
    ]
    rename_map = {
        "eligible_records": "Eligible Records",
        "early_pct_eligible": "Early % (Eligible)",
        "on_time_exact_pct_eligible": "Exact On Time % (Eligible)",
        "delayed_rate_pct_eligible": "Delayed % (Eligible)",
        "avg_positive_delay_days_eligible": "Avg Pos. Delay (d)",
        "total_positive_delay_days_eligible": "Total Pos. Delay (d)",
        "delay_index": "Delay Index",
        "total_records": "All Segment Records",
        "canceled_records": "Canceled",
        "canceled_pct_of_total": "Canceled % (All)",
    }
    render_themed_dataframe(
        seg_table[display_cols].rename(columns=rename_map),
        hide_index=True,
    )


if __name__ == "__main__":
    main()

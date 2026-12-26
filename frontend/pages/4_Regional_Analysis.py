"""Page 4 — Regional Analysis (Order Region only; no coordinate mapping)."""

from __future__ import annotations

import sys
from pathlib import Path

import plotly.graph_objects as go
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from frontend.dashboard_utils import (  # noqa: E402
    ensure_no_pii_columns,
    fmt_int,
    fmt_pct,
    load_and_prepare_page,
    render_empty_state,
    render_note,
    render_section_title,
    render_themed_dataframe,
    style_plotly_fig,
)


def main() -> None:
    """Render Page 4: Regional Delay Analysis."""
    bundle = load_and_prepare_page(
        page_title="Regional Analysis",
        page_icon="🌍",
        header_title="Regional Analysis",
        header_subtitle=(
            "Order Region delayed-record rates, Regional Delay Index vs cohort benchmark (100), "
            "and sample-size flags"
        ),
    )
    if bundle is None:
        return

    render_note(
        "<strong>Geographic &amp; Index Note:</strong> Regional analysis uses "
        "<code>Order Region</code> only — <code>Latitude</code> and <code>Longitude</code> "
        "are excluded due to documented US/Puerto Rico geocoding anomalies, so no coordinate "
        "maps are displayed. The <em>Regional Delay Index</em> compares each region's delay "
        "rate to the overall filtered primary cohort "
        f"(<strong>100</strong> = {fmt_pct(bundle['overall_cohort_delay_rate_pct'], 2)}; "
        "<strong>&gt;100</strong> = higher delay rate; <strong>&lt;100</strong> = lower delay rate)."
    )

    if bundle["is_empty_filter"] or bundle["is_empty_eligible"]:
        render_empty_state(
            "No primary eligible records match the selected filters.",
            "Adjust or reset the sidebar filters to inspect regional KPIs.",
        )
        return

    reg_df = ensure_no_pii_columns(bundle["group_tables"]["regional"].copy())
    low_vol = reg_df[reg_df["is_low_volume_group"]]
    if not low_vol.empty:
        low_names = ", ".join(
            f"{r['Order Region']} (n={int(r['eligible_records'])})"
            for _, r in low_vol.iterrows()
        )
        render_note(
            f"<strong>Low-Volume Warning:</strong> {len(low_vol)} region(s) have fewer than "
            f"30 eligible records under the current filters and are flagged "
            f"<code>LOW_VOLUME</code> (retained, not dropped): {low_names}.",
            warning=True,
        )

    valid_reg = reg_df[reg_df["eligible_records"] > 0].copy()
    if valid_reg.empty:
        render_empty_state("No regions have eligible records under the current filters.")
        return

    p = bundle["palette"]
    overall_rate = bundle["overall_cohort_delay_rate_pct"]
    chart_height = max(360, 26 * len(valid_reg) + 120)

    render_section_title("Regional Delay Rate & Delay Index", icon="globe")
    col_l, col_r = st.columns(2)

    with col_l:
        rate_sorted = valid_reg.sort_values("delayed_rate_pct_eligible", ascending=True)
        fig_rate = go.Figure(
            go.Bar(
                y=rate_sorted["Order Region"],
                x=rate_sorted["delayed_rate_pct_eligible"],
                orientation="h",
                marker_color=[
                    p["actual"] if lv else p["delayed"]
                    for lv in rate_sorted["is_low_volume_group"]
                ],
                text=[
                    f"{r['delayed_rate_pct_eligible']:.1f}% (n={int(r['eligible_records']):,})"
                    for _, r in rate_sorted.iterrows()
                ],
                textposition="outside",
                hovertemplate="<b>%{y}</b><br>Delayed: %{x:.2f}%<extra></extra>",
            )
        )
        if overall_rate is not None:
            fig_rate.add_vline(
                x=overall_rate,
                line_dash="dash",
                line_color=p["chart_ref_line"],
                annotation_text=f"Cohort Avg ({overall_rate:.1f}%)",
                annotation_position="top right",
            )
        fig_rate.update_layout(
            title="Regional Delayed Rate % (Primary Cohort)",
            xaxis=dict(
                title="Delayed Rate (%)",
                range=[0, max(rate_sorted["delayed_rate_pct_eligible"].max(), 10) + 22],
            ),
            showlegend=False,
        )
        st.plotly_chart(style_plotly_fig(fig_rate, height=chart_height), width="stretch")

    with col_r:
        idx_valid = valid_reg.dropna(subset=["regional_delay_index"]).sort_values(
            "regional_delay_index", ascending=True
        )
        if idx_valid.empty:
            render_empty_state(
                "Regional Delay Index is undefined.",
                "Overall cohort delay rate is 0%, so relative index division is skipped.",
            )
        else:
            bar_colors = [
                p["delayed"] if v > 100 else p["on_time"]
                for v in idx_valid["regional_delay_index"]
            ]
            fig_idx = go.Figure(
                go.Bar(
                    y=idx_valid["Order Region"],
                    x=idx_valid["regional_delay_index"],
                    orientation="h",
                    marker_color=bar_colors,
                    text=[
                        f"{r['regional_delay_index']:.1f}"
                        + (" *" if r["is_low_volume_group"] else "")
                        for _, r in idx_valid.iterrows()
                    ],
                    textposition="outside",
                    hovertemplate="<b>%{y}</b><br>Delay Index: %{x:.2f}<extra></extra>",
                )
            )
            fig_idx.add_vline(
                x=100,
                line_dash="dash",
                line_color=p["chart_ref_line"],
                annotation_text="Benchmark = 100",
                annotation_position="top right",
            )
            fig_idx.update_layout(
                title="Regional Delay Index (100 = Filtered Cohort Avg)",
                xaxis=dict(
                    title="Regional Delay Index",
                    range=[0, max(idx_valid["regional_delay_index"].max(), 105) * 1.18],
                ),
                showlegend=False,
            )
            st.plotly_chart(style_plotly_fig(fig_idx, height=chart_height), width="stretch")

    render_section_title("Sortable Regional KPI Table", icon="layers")
    display_cols = [
        "Order Region",
        "eligible_records",
        "delayed_eligible",
        "delayed_rate_pct_eligible",
        "regional_delay_index",
        "avg_positive_delay_days_eligible",
        "total_records",
        "canceled_records",
        "canceled_pct_of_total",
        "sample_size_flag",
    ]
    rename_map = {
        "eligible_records": "Eligible Records",
        "delayed_eligible": "Delayed",
        "delayed_rate_pct_eligible": "Delayed % (Eligible)",
        "regional_delay_index": "Regional Delay Index",
        "avg_positive_delay_days_eligible": "Avg Pos. Delay (d)",
        "total_records": "All Records",
        "canceled_records": "Canceled",
        "canceled_pct_of_total": "Canceled % (All)",
        "sample_size_flag": "Sample Flag",
    }
    render_themed_dataframe(
        reg_df[display_cols].rename(columns=rename_map),
        hide_index=True,
    )
    st.caption(
        f"Click any column header to sort. Eligible records shown: {fmt_int(bundle['eligible_count'])}."
    )


if __name__ == "__main__":
    main()

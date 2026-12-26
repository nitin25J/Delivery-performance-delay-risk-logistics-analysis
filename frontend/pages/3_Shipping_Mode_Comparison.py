"""Page 3 — Shipping Mode Comparison."""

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
    fmt_days,
    fmt_int,
    load_and_prepare_page,
    render_empty_state,
    render_note,
    render_section_title,
    render_themed_dataframe,
    style_plotly_fig,
)


def main() -> None:
    """Render Page 3: Shipping Mode Comparison."""
    bundle = load_and_prepare_page(
        page_title="Shipping Mode Comparison",
        page_icon="🚢",
        header_title="Shipping Mode Comparison",
        header_subtitle=(
            "Comparative delivery performance, project-defined Efficiency Index, and "
            "cancellation rates across shipping modes"
        ),
    )
    if bundle is None:
        return

    render_note(
        "<strong>KPI-4 Note (Project-Defined Metric):</strong> The "
        "<em>Shipping Mode Efficiency Index</em> (0–100) is a project-defined comparative "
        "index, not an externally standardized industry metric. A higher score indicates a "
        "lower normalized positive-delay burden per eligible record "
        f"(<code>global_max_positive_delay_days = {fmt_days(bundle['global_max_positive_delay_days'], 1)}</code> "
        "in the current filtered primary cohort). Descriptive differences do <strong>not</strong> "
        "prove causation. Delay percentages use <strong>eligible mode records</strong>; "
        "cancellation percentages use <strong>all mode records</strong>."
    )

    if bundle["is_empty_filter"] or bundle["is_empty_eligible"]:
        render_empty_state(
            "No primary eligible records match the selected filters.",
            "Adjust or reset the sidebar filters to compare shipping modes.",
        )
        return

    ship_df = ensure_no_pii_columns(bundle["group_tables"]["shipping_mode"].copy())
    valid_ship = ship_df[ship_df["eligible_records"] > 0]
    if valid_ship.empty:
        render_empty_state("No shipping modes have eligible records under the current filters.")
        return

    p = bundle["palette"]
    modes = valid_ship["Shipping Mode"].tolist()

    render_section_title("Shipping Mode Comparative Charts", icon="truck")
    row1_l, row1_r = st.columns(2)

    with row1_l:
        fig_del = go.Figure(
            go.Bar(
                x=modes,
                y=valid_ship["delayed_rate_pct_eligible"],
                marker_color=p["delayed"],
                text=[
                    f"{r['delayed_rate_pct_eligible']:.2f}%<br>({int(r['delayed_eligible']):,} / {int(r['eligible_records']):,})"
                    for _, r in valid_ship.iterrows()
                ],
                textposition="outside",
            )
        )
        fig_del.update_layout(
            title="Delayed Rate (%) by Shipping Mode (Eligible Denom)",
            yaxis=dict(
                title="Delayed Rate (%)",
                range=[0, max(valid_ship["delayed_rate_pct_eligible"].max(), 10) * 1.25],
            ),
            showlegend=False,
        )
        st.plotly_chart(style_plotly_fig(fig_del, height=355), width="stretch")

    with row1_r:
        fig_eff = go.Figure(
            go.Bar(
                x=modes,
                y=valid_ship["shipping_mode_efficiency_index"],
                marker_color=p["navy"],
                text=[
                    f"{v:.2f}" if v is not None else "N/A"
                    for v in valid_ship["shipping_mode_efficiency_index"]
                ],
                textposition="outside",
            )
        )
        fig_eff.update_layout(
            title="Shipping Mode Efficiency Index (0–100, Higher = Lower Delay Burden)",
            yaxis=dict(title="Efficiency Index", range=[0, 114]),
            showlegend=False,
        )
        st.plotly_chart(style_plotly_fig(fig_eff, height=355), width="stretch")

    row2_l, row2_r = st.columns(2)

    with row2_l:
        avg_delay_vals = valid_ship["avg_positive_delay_days_eligible"].fillna(0)
        fig_avg = go.Figure(
            go.Bar(
                x=modes,
                y=avg_delay_vals,
                marker_color=p["actual"],
                text=[
                    f"{v:.2f}d" if pd_notna else "No delays"
                    for v, pd_notna in zip(
                        avg_delay_vals,
                        valid_ship["avg_positive_delay_days_eligible"].notna(),
                    )
                ],
                textposition="outside",
            )
        )
        fig_avg.update_layout(
            title="Average Positive Delay (Days) — Delayed Eligible Records Only",
            yaxis=dict(title="Days", range=[0, max(avg_delay_vals.max(), 1.0) * 1.28]),
            showlegend=False,
        )
        st.plotly_chart(style_plotly_fig(fig_avg, height=355), width="stretch")

    with row2_r:
        fig_can = go.Figure(
            go.Bar(
                x=ship_df["Shipping Mode"],
                y=ship_df["canceled_pct_of_all_mode_records"],
                marker_color=p["canceled"],
                text=[
                    f"{r['canceled_pct_of_all_mode_records']:.2f}%<br>({int(r['canceled_records']):,} / {int(r['total_mode_records']):,})"
                    for _, r in ship_df.iterrows()
                ],
                textposition="outside",
            )
        )
        fig_can.update_layout(
            title="Cancellation % by Shipping Mode (All Mode Records Denom)",
            yaxis=dict(
                title="Cancellation (%)",
                range=[0, max(ship_df["canceled_pct_of_all_mode_records"].max(), 1.0) * 1.32],
            ),
            showlegend=False,
        )
        st.plotly_chart(style_plotly_fig(fig_can, height=355), width="stretch")

    render_section_title("Shipping Mode Aggregate KPI Table", icon="layers")
    display_cols = [
        "Shipping Mode",
        "eligible_records",
        "early_eligible",
        "on_time_exact_eligible",
        "delayed_eligible",
        "delayed_rate_pct_eligible",
        "avg_positive_delay_days_eligible",
        "total_positive_delay_days_eligible",
        "shipping_mode_efficiency_index",
        "total_mode_records",
        "canceled_records",
        "canceled_pct_of_all_mode_records",
    ]
    rename_map = {
        "eligible_records": "Eligible Records",
        "early_eligible": "Early",
        "on_time_exact_eligible": "Exact On Time",
        "delayed_eligible": "Delayed",
        "delayed_rate_pct_eligible": "Delayed % (Eligible)",
        "avg_positive_delay_days_eligible": "Avg Pos. Delay (d)",
        "total_positive_delay_days_eligible": "Total Pos. Delay (d)",
        "shipping_mode_efficiency_index": "Efficiency Index",
        "total_mode_records": "All Mode Records",
        "canceled_records": "Canceled",
        "canceled_pct_of_all_mode_records": "Canceled % (All)",
    }
    render_themed_dataframe(
        ship_df[display_cols].rename(columns=rename_map),
        hide_index=True,
    )
    st.caption(
        f"Global maximum positive delay normalizer (filtered primary cohort): "
        f"{fmt_days(bundle['global_max_positive_delay_days'], 1)} | "
        f"Total primary eligible records: {fmt_int(bundle['eligible_count'])}."
    )


if __name__ == "__main__":
    main()

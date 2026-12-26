"""Page 2 — Delay Risk Analysis."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from frontend.dashboard_utils import (  # noqa: E402
    ensure_no_pii_columns,
    fmt_days,
    fmt_int,
    fmt_pct,
    get_heatmap_colorscale,
    load_and_prepare_page,
    render_empty_state,
    render_kpi_card,
    render_note,
    render_section_title,
    render_themed_dataframe,
    style_plotly_fig,
)


def _risk_crosstab(df: pd.DataFrame) -> pd.DataFrame:
    """Build a 2×3 Late_delivery_risk vs duration_class crosstab."""
    classes = ["Early", "On Time", "Delayed"]
    if df.empty:
        return pd.DataFrame(0, index=[0, 1], columns=classes)
    ct = pd.crosstab(df["Late_delivery_risk"], df["duration_class"])
    return ct.reindex(index=[0, 1], columns=classes, fill_value=0)


def main() -> None:
    """Render Page 2: Delay Risk Analysis."""
    bundle = load_and_prepare_page(
        page_title="Delay Risk Analysis",
        page_icon="⚠️",
        header_title="Delay Risk Analysis",
        header_subtitle=(
            "Duration-difference patterns, positive-delay magnitudes, and source "
            "Late_delivery_risk consistency audit"
        ),
    )
    if bundle is None:
        return

    render_note(
        "<strong>Important Methodology Notice:</strong> <code>Late_delivery_risk</code> "
        "is a <strong>source-supplied flag</strong>, not an AI/ML prediction or probability "
        "of future delay. Across non-canceled records in this dataset, it matches "
        "<code>duration_diff &gt; 0</code> identically (0 disagreements). On canceled "
        "records, it is recorded as <code>0</code> even when actual duration exceeds scheduled duration.",
        warning=True,
    )

    if bundle["is_empty_filter"] or bundle["is_empty_eligible"]:
        render_empty_state(
            "No primary eligible records match the selected filters.",
            "Adjust or reset the sidebar filters to inspect delay patterns and risk consistency.",
        )
        return

    p = bundle["palette"]
    otd = bundle["otd"]
    delay = bundle["delay"]
    risk = bundle["risk"]
    cohorts = bundle["cohorts"]
    elig_df = cohorts["eligible_df"]
    nc_df = cohorts["non_canceled_df"]
    can_df = cohorts["canceled_df"]

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card(
            "Delayed Record Rate",
            fmt_pct(otd["delayed_rate_pct"], 4),
            f"{fmt_int(otd['delayed_count'])} / {fmt_int(otd['denominator'])} eligible",
            p["delayed"],
            icon="alert",
        )
    with c2:
        render_kpi_card(
            "Avg Positive Delay",
            fmt_days(delay["avg_positive_delay_days"], 4),
            f"Median: {fmt_days(delay['median_positive_delay_days'], 1)} | Max: {fmt_days(delay['max_positive_delay_days'], 1)}",
            p["actual"],
            icon="clock",
        )
    with c3:
        render_kpi_card(
            "Mean Signed Duration Diff",
            fmt_days(delay["overall_mean_signed_duration_diff_days"], 4),
            f"Across all {fmt_int(delay['eligible_records'])} eligible records",
            p["navy"],
            icon="gauge",
        )
    with c4:
        render_kpi_card(
            "Risk vs Duration Disagreements",
            fmt_int(risk["risk_vs_duration_disagreements"]),
            f"Primary cohort (agreements: {fmt_int(risk['risk_vs_duration_agreements'])})",
            p["on_time"] if risk["risk_vs_duration_disagreements"] == 0 else p["delayed"],
            icon="check" if risk["risk_vs_duration_disagreements"] == 0 else "alert",
        )

    render_section_title("Duration Classification & Delay-Gap Distribution (Primary Cohort)", icon="chart")
    col1, col2 = st.columns(2)

    with col1:
        cats = ["Early", "On Time", "Delayed"]
        counts = [otd["early_count"], otd["on_time_exact_count"], otd["delayed_count"]]
        pcts = [otd["early_pct"], otd["on_time_exact_pct"], otd["delayed_rate_pct"]]
        fig_cls = go.Figure(
            go.Bar(
                x=cats,
                y=counts,
                marker_color=[p["early"], p["on_time"], p["delayed"]],
                text=[f"{c:,}<br>({p:.2f}%)" for c, p in zip(counts, pcts)],
                textposition="outside",
            )
        )
        fig_cls.update_layout(
            title=f"Duration Classification (n={otd['denominator']:,})",
            yaxis=dict(title="Eligible Records", range=[0, max(counts) * 1.24]),
            showlegend=False,
        )
        st.plotly_chart(style_plotly_fig(fig_cls, height=350), width="stretch")

    with col2:
        diffs = sorted(elig_df["duration_diff"].unique().tolist())
        diff_counts = [int((elig_df["duration_diff"] == d).sum()) for d in diffs]
        diff_colors = [
            p["early"] if d < 0 else (p["on_time"] if d == 0 else p["delayed"])
            for d in diffs
        ]
        fig_hist = go.Figure(
            go.Bar(
                x=[f"{int(d):+d}d" if d != 0 else "0d" for d in diffs],
                y=diff_counts,
                marker_color=diff_colors,
                text=[f"{c:,}" for c in diff_counts],
                textposition="outside",
            )
        )
        fig_hist.update_layout(
            title=f"Duration Difference Histogram (Actual − Scheduled, n={len(elig_df):,})",
            xaxis_title="Duration Difference (Days)",
            yaxis=dict(title="Eligible Records", range=[0, max(diff_counts) * 1.2]),
            showlegend=False,
        )
        st.plotly_chart(style_plotly_fig(fig_hist, height=350), width="stretch")

    render_section_title("Positive Delay Magnitude (Delayed Eligible Records Only)", icon="clock")
    pos_df = elig_df[elig_df["duration_diff"] > 0]
    if pos_df.empty:
        render_empty_state("No delayed eligible records exist in the selected filter combination.")
    else:
        pdays = sorted(pos_df["duration_diff"].unique().tolist())
        pcounts = [int((pos_df["duration_diff"] == d).sum()) for d in pdays]
        ptotal = len(pos_df)
        fig_pos = go.Figure(
            go.Bar(
                x=[f"+{int(d)} day" if d == 1 else f"+{int(d)} days" for d in pdays],
                y=pcounts,
                marker_color=p["actual"],
                text=[f"{c:,}<br>({c / ptotal * 100:.2f}%)" for c in pcounts],
                textposition="outside",
            )
        )
        fig_pos.update_layout(
            title=f"Positive Delay Distribution (Delayed Eligible Only, n={ptotal:,})",
            xaxis_title="Positive Delay Magnitude",
            yaxis=dict(title="Delayed Eligible Records", range=[0, max(pcounts) * 1.24]),
            showlegend=False,
        )
        st.plotly_chart(style_plotly_fig(fig_pos, height=330), width="stretch")

    render_section_title("Source Late_delivery_risk vs Duration Classification", icon="layers")
    h1, h2 = st.columns(2)

    for col_box, sub_df, title_text, scale_variant in [
        (h1, elig_df, f"Primary Eligible Cohort (n={len(elig_df):,})", "primary"),
        (h2, can_df, f"Canceled Records (n={len(can_df):,})", "secondary"),
    ]:
        with col_box:
            if sub_df.empty:
                render_empty_state(f"No records in {title_text}.")
                continue
            ct = _risk_crosstab(sub_df)
            denom = len(sub_df)
            z = ct.to_numpy()
            text_mat = np.array(
                [
                    [f"{int(z[r, c]):,}<br>({z[r, c] / denom * 100:.1f}%)" for c in range(3)]
                    for r in range(2)
                ]
            )
            fig_hm = go.Figure(
                data=go.Heatmap(
                    z=z,
                    x=["Early", "On Time", "Delayed"],
                    y=["Risk = 0", "Risk = 1"],
                    text=text_mat,
                    texttemplate="%{text}",
                    textfont=dict(color=p["heatmap_text_color"], size=12),
                    colorscale=get_heatmap_colorscale(scale_variant),
                    showscale=False,
                    hovertemplate="<b>%{y} | %{x}</b><br>Count: %{z:,}<extra></extra>",
                )
            )
            fig_hm.update_layout(
                title=title_text,
                xaxis_title="Duration Classification",
                yaxis_title="Source Late_delivery_risk",
            )
            st.plotly_chart(style_plotly_fig(fig_hm, height=310), width="stretch")

    # Disagreement explanation table
    can_disagree_mask = (can_df["duration_diff"] > 0) != (can_df["Late_delivery_risk"] == 1)
    can_disagree = int(can_disagree_mask.sum())
    can_delayed_r0 = int(((can_df["duration_diff"] > 0) & (can_df["Late_delivery_risk"] == 0)).sum())
    can_not_delayed_r1 = int(((can_df["duration_diff"] <= 0) & (can_df["Late_delivery_risk"] == 1)).sum())
    nc_disagree = int(((nc_df["duration_diff"] > 0) != (nc_df["Late_delivery_risk"] == 1)).sum())
    audit_df = ensure_no_pii_columns(
        pd.DataFrame(
            [
                {
                    "Cohort": "Primary Eligible (COMPLETE & Non-Canceled)",
                    "Records": len(elig_df),
                    "Risk=1 Count": risk["numerator_risk_1"],
                    "Delayed Count (duration_diff > 0)": risk["delayed_by_duration_count"],
                    "Agreements": risk["risk_vs_duration_agreements"],
                    "Disagreements": risk["risk_vs_duration_disagreements"],
                },
                {
                    "Cohort": "All Non-Canceled (Reference)",
                    "Records": len(nc_df),
                    "Risk=1 Count": bundle["risk_nc_ref"]["numerator_risk_1"],
                    "Delayed Count (duration_diff > 0)": bundle["risk_nc_ref"]["delayed_by_duration_count"],
                    "Agreements": len(nc_df) - nc_disagree,
                    "Disagreements": nc_disagree,
                },
                {
                    "Cohort": "Canceled Records (Shipping canceled)",
                    "Records": len(can_df),
                    "Risk=1 Count": int((can_df["Late_delivery_risk"] == 1).sum()),
                    "Delayed Count (duration_diff > 0)": int((can_df["duration_diff"] > 0).sum()),
                    "Agreements": len(can_df) - can_disagree,
                    "Disagreements": can_disagree,
                },
            ]
        )
    )
    render_themed_dataframe(audit_df, hide_index=True)

    insight_html = (
        '<div class="insight-box">'
        "<strong>Disagreement Summary:</strong> Inside the primary eligible cohort and all non-canceled records, "
        f"there are <strong>{fmt_int(nc_disagree)}</strong> disagreements between <code>Late_delivery_risk</code> "
        f"and <code>duration_diff &gt; 0</code>. Within canceled records, there are "
        f"<strong>{fmt_int(can_disagree)}</strong> total disagreements "
        f"(<code>duration_diff &gt; 0</code> with <code>risk=0</code>: {fmt_int(can_delayed_r0)}; "
        f"<code>duration_diff &lt;= 0</code> with <code>risk=1</code>: {fmt_int(can_not_delayed_r1)}). "
        "The source flag is never overwritten and is kept separate from duration-based KPIs."
        "</div>"
    )
    st.markdown(insight_html, unsafe_allow_html=True)


if __name__ == "__main__":
    main()

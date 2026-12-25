"""Reusable Delivery KPIs and Analytical Engine (Phase 4).

Calculates the five core project KPIs on the cleaned APL Logistics dataset:
1. On-Time Delivery Rate (%)
2. Average Delivery Delay (Days)
3. Late Delivery Risk Ratio (%)
4. Shipping Mode Efficiency Index (project-defined comparative index)
5. Regional Delay Index (project-defined comparative index)

Cohort policy:
- Primary KPI cohort: ``Order Status == "COMPLETE"`` AND
  ``Delivery Status != "Shipping canceled"`` with valid numeric durations.
- Supporting comparison cohort: all non-canceled records
  (``Delivery Status != "Shipping canceled"``), explicitly labelled.
- Canceled records remain excluded from primary KPI denominators and are
  tracked separately for reconciliation and cancellation percentages.

Important unit-of-observation note:
- No verified unique Shipment ID or Order ID exists in this dataset; all KPIs
  represent record-level indicators for the specified cohort.
- Zero customer-level personal information is exported by this module.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from backend.src.eda import (
    CANCELED_STATUS_VALUE,
    CUSTOMER_SEGMENT_ORDER,
    DELIVERY_STATUS_ORDER,
    SHIPPING_MODE_ORDER,
    load_cleaned_dataset,
    prepare_eda_frame,
    validate_eda_input,
)
from backend.src.utils import (
    ensure_directory,
    resolve_project_path,
    to_relative_display_path,
)

DEFAULT_PHASE4_DIR = resolve_project_path(Path("backend") / "reports" / "phase4")
PRIMARY_ORDER_STATUS = "COMPLETE"
DEFAULT_MIN_SAMPLE_THRESHOLD = 30


def _safe_pct(numerator: int | float, denominator: int | float, decimals: int = 4) -> float | None:
    """Compute percentage safely, returning ``None`` when denominator is zero."""
    if not denominator:
        return None
    return round(float(numerator) / float(denominator) * 100.0, decimals)


def _md_table(df_in: pd.DataFrame) -> str:
    """Format a DataFrame as a GitHub-flavored Markdown table."""
    cols = df_in.columns.tolist()
    header = "| " + " | ".join(str(c) for c in cols) + " |"
    sep = "| " + " | ".join("---" for _ in cols) + " |"
    rows = [
        "| " + " | ".join("" if pd.isna(v) else str(v) for v in row) + " |"
        for row in df_in.itertuples(index=False, name=None)
    ]
    return "\n".join([header, sep, *rows])


def load_kpi_dataset(filepath: str | Path | None = None) -> tuple[pd.DataFrame, str]:
    """Load the cleaned logistics dataset preserving ZIP codes as strings."""
    return load_cleaned_dataset(filepath)


def build_kpi_cohorts(df: pd.DataFrame) -> dict[str, Any]:
    """Validate input data and construct primary, comparison, and canceled cohorts.

    Primary eligible cohort requires BOTH:
    - ``Order Status == "COMPLETE"``
    - ``Delivery Status != "Shipping canceled"``
    plus finite numeric actual and scheduled shipping durations.

    Raises:
        ValueError / TypeError: Propagated from ``validate_eda_input`` when
            required columns, types, or binary risk constraints fail.
    """
    validation = validate_eda_input(df)
    all_df = prepare_eda_frame(df)

    valid_durations = (
        np.isfinite(all_df["Days for shipping (real)"])
        & np.isfinite(all_df["Days for shipment (scheduled)"])
    )
    non_canceled_mask = ~all_df["is_canceled"] & valid_durations
    eligible_mask = (all_df["Order Status"] == PRIMARY_ORDER_STATUS) & non_canceled_mask
    canceled_mask = all_df["is_canceled"]

    eligible_df = all_df.loc[eligible_mask].copy()
    non_canceled_df = all_df.loc[non_canceled_mask].copy()
    canceled_df = all_df.loc[canceled_mask].copy()

    return {
        "validation": validation,
        "all_df": all_df,
        "eligible_df": eligible_df,
        "non_canceled_df": non_canceled_df,
        "canceled_df": canceled_df,
        "invalid_duration_rows_excluded": int((~valid_durations).sum()),
    }


def build_cohort_reconciliation(all_df: pd.DataFrame) -> pd.DataFrame:
    """Reconcile ``Order Status`` × ``Delivery Status`` against primary KPI eligibility.

    A record is counted in ``primary_eligible_record_count`` only when:
    - ``Order Status == "COMPLETE"``
    - ``Delivery Status != "Shipping canceled"``
    - Both actual and scheduled shipping durations are finite numeric values.
    """
    total_records = len(all_df)
    valid_durations = (
        np.isfinite(pd.to_numeric(all_df["Days for shipping (real)"], errors="coerce"))
        & np.isfinite(pd.to_numeric(all_df["Days for shipment (scheduled)"], errors="coerce"))
    )
    order_statuses = sorted(all_df["Order Status"].dropna().astype(str).unique().tolist())
    delivery_statuses = [
        ds for ds in DELIVERY_STATUS_ORDER if ds in set(all_df["Delivery Status"].dropna().unique())
    ]
    extra_delivery = sorted(
        set(all_df["Delivery Status"].dropna().astype(str).unique()) - set(delivery_statuses)
    )
    delivery_statuses.extend(extra_delivery)

    rows: list[dict[str, Any]] = []
    for order_status in order_statuses:
        for delivery_status in delivery_statuses:
            combo_mask = (
                (all_df["Order Status"] == order_status)
                & (all_df["Delivery Status"] == delivery_status)
            )
            count = int(combo_mask.sum())
            if count == 0:
                continue

            invalid_dur_count = int((combo_mask & ~valid_durations).sum())
            if delivery_status == CANCELED_STATUS_VALUE:
                primary_eligible_count = 0
                classification = "Excluded: Canceled"
                included = False
            elif order_status != PRIMARY_ORDER_STATUS:
                primary_eligible_count = 0
                classification = "Excluded: Non-COMPLETE Non-Canceled"
                included = False
            else:
                primary_eligible_count = count - invalid_dur_count
                if primary_eligible_count == count:
                    classification = "Primary Eligible (COMPLETE & Non-Canceled)"
                    included = True
                elif primary_eligible_count == 0:
                    classification = "Excluded: Invalid Duration (COMPLETE & Non-Canceled)"
                    included = False
                else:
                    classification = "Mixed: Valid Primary Eligible & Excluded Invalid Duration"
                    included = True

            rows.append(
                {
                    "order_status": order_status,
                    "delivery_status": delivery_status,
                    "record_count": count,
                    "primary_eligible_record_count": primary_eligible_count,
                    "invalid_duration_excluded_count": invalid_dur_count,
                    "pct_of_all_records": _safe_pct(count, total_records, decimals=4),
                    "cohort_classification": classification,
                    "included_in_primary_kpi_cohort": included,
                }
            )

    return pd.DataFrame(rows)


def calculate_on_time_delivery_rate(
    cohort_df: pd.DataFrame,
    cohort_label: str = "Primary Eligible (COMPLETE & Non-Canceled)",
) -> dict[str, Any]:
    """Calculate KPI 1: On-Time Delivery Rate (%) for a cohort.

    Formula: ``(count(duration_diff <= 0) / total_cohort_records) * 100``.
    Early records (``duration_diff < 0``) meet the scheduled duration and are
    included in the numerator.
    """
    denom = len(cohort_df)
    if denom == 0:
        return {
            "cohort_scope": cohort_label,
            "denominator": 0,
            "early_count": 0,
            "on_time_exact_count": 0,
            "on_time_or_early_count": 0,
            "delayed_count": 0,
            "early_pct": None,
            "on_time_exact_pct": None,
            "on_time_delivery_rate_pct": None,
            "delayed_rate_pct": None,
            "pct_sum_check": None,
        }

    early = int((cohort_df["duration_diff"] < 0).sum())
    on_time_exact = int((cohort_df["duration_diff"] == 0).sum())
    delayed = int((cohort_df["duration_diff"] > 0).sum())
    numerator = early + on_time_exact

    early_pct = _safe_pct(early, denom, decimals=4)
    on_time_exact_pct = _safe_pct(on_time_exact, denom, decimals=4)
    delayed_pct = _safe_pct(delayed, denom, decimals=4)
    otd_pct = _safe_pct(numerator, denom, decimals=4)

    return {
        "cohort_scope": cohort_label,
        "denominator": int(denom),
        "early_count": early,
        "on_time_exact_count": on_time_exact,
        "on_time_or_early_count": numerator,
        "delayed_count": delayed,
        "early_pct": early_pct,
        "on_time_exact_pct": on_time_exact_pct,
        "on_time_delivery_rate_pct": otd_pct,
        "delayed_rate_pct": delayed_pct,
        "pct_sum_check": round(early_pct + on_time_exact_pct + delayed_pct, 4)
        if early_pct is not None and on_time_exact_pct is not None and delayed_pct is not None
        else None,
    }


def calculate_average_delivery_delay(
    cohort_df: pd.DataFrame,
    cohort_label: str = "Primary Eligible (COMPLETE & Non-Canceled)",
) -> dict[str, Any]:
    """Calculate KPI 2: Average Delivery Delay (Days) among delayed records only.

    Formula: ``mean(duration_diff)`` where ``duration_diff > 0``.
    """
    eligible_count = len(cohort_df)
    if eligible_count == 0:
        return {
            "cohort_scope": cohort_label,
            "eligible_records": 0,
            "delayed_records_count": 0,
            "avg_positive_delay_days": None,
            "median_positive_delay_days": None,
            "max_positive_delay_days": None,
            "total_positive_delay_days": 0.0,
            "overall_mean_signed_duration_diff_days": None,
        }

    positive_delays = cohort_df.loc[cohort_df["duration_diff"] > 0, "duration_diff"]
    delayed_count = int(len(positive_delays))
    total_positive = float(positive_delays.sum()) if delayed_count else 0.0

    return {
        "cohort_scope": cohort_label,
        "eligible_records": int(eligible_count),
        "delayed_records_count": delayed_count,
        "avg_positive_delay_days": (
            round(float(positive_delays.mean()), 4) if delayed_count else None
        ),
        "median_positive_delay_days": (
            round(float(positive_delays.median()), 4) if delayed_count else None
        ),
        "max_positive_delay_days": (
            round(float(positive_delays.max()), 4) if delayed_count else None
        ),
        "total_positive_delay_days": round(total_positive, 4),
        "overall_mean_signed_duration_diff_days": round(
            float(cohort_df["duration_diff"].mean()), 4
        ),
    }


def calculate_late_delivery_risk_ratio(
    cohort_df: pd.DataFrame,
    cohort_label: str = "Primary Eligible (COMPLETE & Non-Canceled)",
) -> dict[str, Any]:
    """Calculate KPI 3: Late Delivery Risk Ratio (%) from source risk flag.

    Formula: ``(count(Late_delivery_risk == 1) / total_cohort_records) * 100``.
    Compares consistency with ``duration_diff > 0`` without treating the
    source-supplied flag as an independent prediction.
    """
    denom = len(cohort_df)
    if denom == 0:
        return {
            "cohort_scope": cohort_label,
            "denominator": 0,
            "numerator_risk_1": 0,
            "late_delivery_risk_ratio_pct": None,
            "delayed_by_duration_count": 0,
            "delayed_by_duration_pct": None,
            "risk_vs_duration_agreements": 0,
            "risk_vs_duration_disagreements": 0,
            "identical_to_duration_delay": None,
            "is_independent_prediction": False,
        }

    risk_flag = cohort_df["Late_delivery_risk"] == 1
    delayed_flag = cohort_df["duration_diff"] > 0
    num_risk_1 = int(risk_flag.sum())
    num_delayed = int(delayed_flag.sum())
    agreements = int((risk_flag == delayed_flag).sum())
    disagreements = denom - agreements

    return {
        "cohort_scope": cohort_label,
        "denominator": int(denom),
        "numerator_risk_1": num_risk_1,
        "late_delivery_risk_ratio_pct": _safe_pct(num_risk_1, denom, decimals=4),
        "delayed_by_duration_count": num_delayed,
        "delayed_by_duration_pct": _safe_pct(num_delayed, denom, decimals=4),
        "risk_vs_duration_agreements": agreements,
        "risk_vs_duration_disagreements": disagreements,
        "identical_to_duration_delay": bool(disagreements == 0),
        "is_independent_prediction": False,
    }


def calculate_shipping_mode_efficiency(
    all_df: pd.DataFrame,
    eligible_df: pd.DataFrame,
    non_canceled_df: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """Calculate KPI 4: Shipping Mode Efficiency Index (project-defined).

    Formula (per Shipping Mode within primary eligible cohort)::

        Efficiency Index = 100 * (
            1 - Total Positive Delay Days
                / (Eligible Records * Global Max Positive Delay Days)
        )

    If no positive delay exists anywhere in the primary eligible cohort, the
    index is set to ``100.0`` and marked with ``NO_POSITIVE_DELAY_BASELINE``.
    Cancellation % uses ALL records of the mode as its denominator and is kept
    strictly separate from eligible delay %.
    """
    all_modes = [
        m for m in SHIPPING_MODE_ORDER if m in set(all_df["Shipping Mode"].dropna().unique())
    ]
    extra_modes = sorted(
        set(all_df["Shipping Mode"].dropna().astype(str).unique()) - set(all_modes)
    )
    modes = all_modes + extra_modes

    positive_eligible = eligible_df.loc[eligible_df["duration_diff"] > 0, "duration_diff"]
    global_max_delay = float(positive_eligible.max()) if not positive_eligible.empty else 0.0

    rows: list[dict[str, Any]] = []
    for mode in modes:
        sub_all = all_df[all_df["Shipping Mode"] == mode]
        sub_elig = eligible_df[eligible_df["Shipping Mode"] == mode]
        sub_nc = (
            non_canceled_df[non_canceled_df["Shipping Mode"] == mode]
            if non_canceled_df is not None
            else pd.DataFrame()
        )

        total_mode = len(sub_all)
        canceled_mode = int(sub_all["is_canceled"].sum())
        elig_n = len(sub_elig)

        early_n = int((sub_elig["duration_diff"] < 0).sum())
        ontime_n = int((sub_elig["duration_diff"] == 0).sum())
        delayed_n = int((sub_elig["duration_diff"] > 0).sum())
        total_pos_delay = float(
            np.maximum(sub_elig["duration_diff"].to_numpy(dtype=float), 0.0).sum()
        ) if elig_n else 0.0
        avg_pos_delay = (
            round(float(total_pos_delay / delayed_n), 4) if delayed_n > 0 else None
        )

        if elig_n == 0:
            efficiency_idx: float | None = None
            index_status = "UNDEFINED_EMPTY_GROUP"
        elif global_max_delay <= 0.0:
            efficiency_idx = 100.0
            index_status = "NO_POSITIVE_DELAY_BASELINE"
        else:
            raw_idx = 100.0 * (1.0 - (total_pos_delay / (elig_n * global_max_delay)))
            efficiency_idx = round(raw_idx, 4)
            index_status = "COMPUTED"

        nc_ref_n = len(sub_nc)
        nc_ref_delayed = int((sub_nc["duration_diff"] > 0).sum()) if nc_ref_n else 0

        rows.append(
            {
                "Shipping Mode": mode,
                "total_mode_records": int(total_mode),
                "canceled_records": canceled_mode,
                "canceled_pct_of_all_mode_records": _safe_pct(canceled_mode, total_mode, decimals=4),
                "eligible_records": int(elig_n),
                "early_eligible": early_n,
                "on_time_exact_eligible": ontime_n,
                "delayed_eligible": delayed_n,
                "early_pct_eligible": _safe_pct(early_n, elig_n, decimals=4),
                "on_time_exact_pct_eligible": _safe_pct(ontime_n, elig_n, decimals=4),
                "on_time_or_early_pct_eligible": _safe_pct(early_n + ontime_n, elig_n, decimals=4),
                "delayed_rate_pct_eligible": _safe_pct(delayed_n, elig_n, decimals=4),
                "avg_positive_delay_days_eligible": avg_pos_delay,
                "total_positive_delay_days_eligible": round(total_pos_delay, 4),
                "global_max_positive_delay_days": round(global_max_delay, 4),
                "shipping_mode_efficiency_index": efficiency_idx,
                "efficiency_index_status": index_status,
                "non_canceled_records_ref": int(nc_ref_n),
                "delayed_pct_non_canceled_ref": _safe_pct(nc_ref_delayed, nc_ref_n, decimals=4),
            }
        )

    return pd.DataFrame(rows)


def calculate_regional_delay_index(
    all_df: pd.DataFrame,
    eligible_df: pd.DataFrame,
    group_col: str = "Order Region",
    min_eligible_records: int = DEFAULT_MIN_SAMPLE_THRESHOLD,
    non_canceled_df: pd.DataFrame | None = None,
    category_order: list[str] | None = None,
) -> pd.DataFrame:
    """Calculate KPI 5: Delay Index relative to the overall primary eligible cohort.

    Formula::

        Delay Index = (Group Delayed Rate / Overall Primary Cohort Delayed Rate) * 100

    Values above 100 indicate a higher delay rate than the primary cohort;
    values below 100 indicate a lower delay rate. Low-volume groups
    (``eligible_records < min_eligible_records``) are preserved and flagged.
    When overall delayed rate is zero or a group is empty, the index is left
    undefined (``None`` / ``NaN``) rather than dividing by zero.
    """
    if group_col not in all_df.columns:
        raise ValueError(f"Grouping column '{group_col}' not found in DataFrame.")
    if min_eligible_records < 0:
        raise ValueError("min_eligible_records must be non-negative.")

    groups = (
        [g for g in category_order if g in set(all_df[group_col].dropna().unique())]
        if category_order is not None
        else sorted(all_df[group_col].dropna().astype(str).unique().tolist())
    )

    overall_elig_n = len(eligible_df)
    overall_delayed_n = int((eligible_df["duration_diff"] > 0).sum()) if overall_elig_n else 0
    overall_delay_rate = (
        (overall_delayed_n / overall_elig_n * 100.0) if overall_elig_n > 0 else None
    )

    index_col_name = "regional_delay_index" if group_col == "Order Region" else "delay_index"
    rows: list[dict[str, Any]] = []

    for grp in groups:
        sub_all = all_df[all_df[group_col] == grp]
        sub_elig = eligible_df[eligible_df[group_col] == grp]
        sub_nc = (
            non_canceled_df[non_canceled_df[group_col] == grp]
            if non_canceled_df is not None
            else pd.DataFrame()
        )

        total_n = len(sub_all)
        canceled_n = int(sub_all["is_canceled"].sum())
        elig_n = len(sub_elig)

        early_n = int((sub_elig["duration_diff"] < 0).sum())
        ontime_n = int((sub_elig["duration_diff"] == 0).sum())
        delayed_n = int((sub_elig["duration_diff"] > 0).sum())
        pos_delays = sub_elig.loc[sub_elig["duration_diff"] > 0, "duration_diff"]
        total_pos_delay = float(pos_delays.sum()) if delayed_n else 0.0
        avg_pos_delay = round(float(pos_delays.mean()), 4) if delayed_n else None

        grp_delay_rate_raw = (delayed_n / elig_n * 100.0) if elig_n > 0 else None
        if grp_delay_rate_raw is None:
            delay_index: float | None = None
            index_status = "UNDEFINED_EMPTY_GROUP"
        elif overall_delay_rate is None or overall_delay_rate == 0.0:
            delay_index = None
            index_status = "UNDEFINED_ZERO_OVERALL_DELAY_RATE"
        else:
            delay_index = round((grp_delay_rate_raw / overall_delay_rate) * 100.0, 4)
            index_status = "COMPUTED"

        is_low_volume = bool(elig_n < min_eligible_records)
        nc_ref_n = len(sub_nc)
        nc_ref_delayed = int((sub_nc["duration_diff"] > 0).sum()) if nc_ref_n else 0

        rows.append(
            {
                group_col: grp,
                "total_records": int(total_n),
                "canceled_records": canceled_n,
                "canceled_pct_of_total": _safe_pct(canceled_n, total_n, decimals=4),
                "eligible_records": int(elig_n),
                "early_eligible": early_n,
                "on_time_exact_eligible": ontime_n,
                "delayed_eligible": delayed_n,
                "on_time_or_early_pct_eligible": _safe_pct(early_n + ontime_n, elig_n, decimals=4),
                "delayed_rate_pct_eligible": _safe_pct(delayed_n, elig_n, decimals=4),
                "overall_cohort_delay_rate_pct": (
                    round(overall_delay_rate, 4) if overall_delay_rate is not None else None
                ),
                "avg_positive_delay_days_eligible": avg_pos_delay,
                "total_positive_delay_days_eligible": round(total_pos_delay, 4),
                index_col_name: delay_index,
                "index_status": index_status,
                "min_sample_threshold": int(min_eligible_records),
                "is_low_volume_group": is_low_volume,
                "sample_size_flag": "LOW_VOLUME" if is_low_volume else "ADEQUATE",
                "non_canceled_records_ref": int(nc_ref_n),
                "delayed_pct_non_canceled_ref": _safe_pct(nc_ref_delayed, nc_ref_n, decimals=4),
            }
        )

    result = pd.DataFrame(rows)
    if not result.empty and category_order is None:
        result = result.sort_values(
            [index_col_name, "eligible_records"],
            ascending=[False, False],
            na_position="last",
        ).reset_index(drop=True)
    return result


def generate_kpi_summary(
    cohorts: dict[str, Any],
    shipping_df: pd.DataFrame,
    regional_df: pd.DataFrame,
) -> pd.DataFrame:
    """Build the consolidated ``kpi_summary.csv`` table with explicit denominators."""
    eligible_df = cohorts["eligible_df"]
    nc_df = cohorts["non_canceled_df"]
    primary_label = "Primary Eligible (COMPLETE & Non-Canceled)"
    nc_label = "Non-Canceled Records (Reference)"

    otd_p = calculate_on_time_delivery_rate(eligible_df, primary_label)
    delay_p = calculate_average_delivery_delay(eligible_df, primary_label)
    risk_p = calculate_late_delivery_risk_ratio(eligible_df, primary_label)

    otd_nc = calculate_on_time_delivery_rate(nc_df, nc_label)
    delay_nc = calculate_average_delivery_delay(nc_df, nc_label)
    risk_nc = calculate_late_delivery_risk_ratio(nc_df, nc_label)

    rows: list[dict[str, Any]] = [
        # KPI 1 — Primary
        {"kpi_id": "KPI-1", "kpi_name": "On-Time Delivery Rate (Early + Exact On Time)", "cohort_scope": primary_label, "metric_type": "primary", "value": otd_p["on_time_delivery_rate_pct"], "unit": "%", "numerator": otd_p["on_time_or_early_count"], "denominator": otd_p["denominator"], "notes": "Record-level; early (duration_diff < 0) + exact on-time (duration_diff == 0)."},
        {"kpi_id": "KPI-1a", "kpi_name": "Early Record Rate", "cohort_scope": primary_label, "metric_type": "breakdown", "value": otd_p["early_pct"], "unit": "%", "numerator": otd_p["early_count"], "denominator": otd_p["denominator"], "notes": "duration_diff < 0."},
        {"kpi_id": "KPI-1b", "kpi_name": "Exact On-Time Duration Rate", "cohort_scope": primary_label, "metric_type": "breakdown", "value": otd_p["on_time_exact_pct"], "unit": "%", "numerator": otd_p["on_time_exact_count"], "denominator": otd_p["denominator"], "notes": "duration_diff == 0."},
        {"kpi_id": "KPI-1c", "kpi_name": "Delayed Record Rate", "cohort_scope": primary_label, "metric_type": "breakdown", "value": otd_p["delayed_rate_pct"], "unit": "%", "numerator": otd_p["delayed_count"], "denominator": otd_p["denominator"], "notes": "duration_diff > 0."},
        # KPI 2 — Primary
        {"kpi_id": "KPI-2", "kpi_name": "Average Delivery Delay (Positive Only)", "cohort_scope": primary_label, "metric_type": "primary", "value": delay_p["avg_positive_delay_days"], "unit": "days", "numerator": delay_p["total_positive_delay_days"], "denominator": delay_p["delayed_records_count"], "notes": "Mean(duration_diff) among delayed eligible records only (duration_diff > 0)."},
        {"kpi_id": "KPI-2a", "kpi_name": "Median Positive Delay", "cohort_scope": primary_label, "metric_type": "breakdown", "value": delay_p["median_positive_delay_days"], "unit": "days", "numerator": "", "denominator": delay_p["delayed_records_count"], "notes": "Delayed eligible records only."},
        {"kpi_id": "KPI-2b", "kpi_name": "Maximum Positive Delay", "cohort_scope": primary_label, "metric_type": "breakdown", "value": delay_p["max_positive_delay_days"], "unit": "days", "numerator": "", "denominator": delay_p["delayed_records_count"], "notes": "Global normalizer used for KPI-4."},
        {"kpi_id": "KPI-2c", "kpi_name": "Overall Mean Signed Duration Difference", "cohort_scope": primary_label, "metric_type": "breakdown", "value": delay_p["overall_mean_signed_duration_diff_days"], "unit": "days", "numerator": "", "denominator": delay_p["eligible_records"], "notes": "Includes negative (early), zero, and positive differences."},
        # KPI 3 — Primary
        {"kpi_id": "KPI-3", "kpi_name": "Late Delivery Risk Ratio (Source Flag)", "cohort_scope": primary_label, "metric_type": "primary", "value": risk_p["late_delivery_risk_ratio_pct"], "unit": "%", "numerator": risk_p["numerator_risk_1"], "denominator": risk_p["denominator"], "notes": f"Source-supplied flag; disagreements with duration_diff > 0: {risk_p['risk_vs_duration_disagreements']}. Not an independent prediction."},
        # KPI 4 — Shipping Mode highlights
        {"kpi_id": "KPI-4", "kpi_name": "Shipping Mode Efficiency Index (Range)", "cohort_scope": primary_label, "metric_type": "project_defined_index", "value": (f"{shipping_df['shipping_mode_efficiency_index'].min():.4f} to {shipping_df['shipping_mode_efficiency_index'].max():.4f}" if not shipping_df.empty and shipping_df["shipping_mode_efficiency_index"].notna().any() else None), "unit": "index (0-100)", "numerator": "", "denominator": "", "notes": "Project-defined comparative index computed separately per mode using eligible_records_mode × global_max_positive_delay_days; see shipping_mode_kpis.csv for mode-specific counts and denominators."},
        # KPI 5 — Regional highlights
        {"kpi_id": "KPI-5", "kpi_name": "Regional Delay Index (Range)", "cohort_scope": primary_label, "metric_type": "project_defined_index", "value": (f"{regional_df['regional_delay_index'].min():.4f} to {regional_df['regional_delay_index'].max():.4f}" if not regional_df.empty and regional_df["regional_delay_index"].notna().any() else None), "unit": "index (100=cohort avg)", "numerator": "", "denominator": otd_p["denominator"], "notes": "Project-defined comparative index showing the range across regional values benchmarked against the overall primary eligible cohort delay rate (100 = cohort avg); see regional_kpis.csv for region-specific counts, denominators, and sample-size flags."},
        # Supporting Non-Canceled Reference
        {"kpi_id": "REF-1", "kpi_name": "On-Time Delivery Rate (Early + Exact On Time)", "cohort_scope": nc_label, "metric_type": "reference", "value": otd_nc["on_time_delivery_rate_pct"], "unit": "%", "numerator": otd_nc["on_time_or_early_count"], "denominator": otd_nc["denominator"], "notes": "Phase 3 reconciliation reference; includes non-COMPLETE non-canceled statuses."},
        {"kpi_id": "REF-2", "kpi_name": "Average Delivery Delay (Positive Only)", "cohort_scope": nc_label, "metric_type": "reference", "value": delay_nc["avg_positive_delay_days"], "unit": "days", "numerator": delay_nc["total_positive_delay_days"], "denominator": delay_nc["delayed_records_count"], "notes": "Phase 3 reconciliation reference."},
        {"kpi_id": "REF-3", "kpi_name": "Late Delivery Risk Ratio (Source Flag)", "cohort_scope": nc_label, "metric_type": "reference", "value": risk_nc["late_delivery_risk_ratio_pct"], "unit": "%", "numerator": risk_nc["numerator_risk_1"], "denominator": risk_nc["denominator"], "notes": f"Phase 3 reconciliation reference; disagreements: {risk_nc['risk_vs_duration_disagreements']}."},
    ]
    return pd.DataFrame(rows)


def generate_group_kpi_tables(
    cohorts: dict[str, Any],
    min_region_sample: int = DEFAULT_MIN_SAMPLE_THRESHOLD,
) -> dict[str, pd.DataFrame]:
    """Generate aggregate KPI tables for Shipping Mode, Region, Market, and Segment."""
    all_df = cohorts["all_df"]
    eligible_df = cohorts["eligible_df"]
    nc_df = cohorts["non_canceled_df"]

    return {
        "shipping_mode": calculate_shipping_mode_efficiency(
            all_df=all_df,
            eligible_df=eligible_df,
            non_canceled_df=nc_df,
        ),
        "regional": calculate_regional_delay_index(
            all_df=all_df,
            eligible_df=eligible_df,
            group_col="Order Region",
            min_eligible_records=min_region_sample,
            non_canceled_df=nc_df,
        ),
        "market": calculate_regional_delay_index(
            all_df=all_df,
            eligible_df=eligible_df,
            group_col="Market",
            min_eligible_records=min_region_sample,
            non_canceled_df=nc_df,
        ),
        "customer_segment": calculate_regional_delay_index(
            all_df=all_df,
            eligible_df=eligible_df,
            group_col="Customer Segment",
            min_eligible_records=min_region_sample,
            non_canceled_df=nc_df,
            category_order=CUSTOMER_SEGMENT_ORDER,
        ),
    }


def generate_kpi_definitions_markdown(
    min_region_sample: int = DEFAULT_MIN_SAMPLE_THRESHOLD,
) -> str:
    """Create ``kpi_definitions.md`` documenting formulas, cohorts, and limitations."""
    return "\n".join(
        [
            "# Phase 4 — KPI Definitions & Methodology",
            "",
            "**Project:** Delivery Performance, Delay Risk, and Logistics Efficiency Analysis in Global Supply Chain Operations  ",
            "**Developer:** Nitin  ",
            "**Input Dataset:** `dataset/processed/cleaned_logistics.csv` (read with `dtype={\"Customer Zipcode\": \"string\"}`)",
            "",
            "## Cohort Definitions & Unit of Observation",
            "",
            "- **Unit of Observation:** All metrics are **record-level indicators**, not verified unique shipment or order counts, because no verified `Shipment ID`, `Order ID`, or `Order Item ID` exists in this dataset.",
            "- **Primary KPI Cohort (`eligible_completed_records`):** `Order Status == \"COMPLETE\"` **AND** `Delivery Status != \"Shipping canceled\"`, with finite numeric `Days for shipping (real)` and `Days for shipment (scheduled)`. `CLOSED` and other intermediate statuses are **excluded** from the primary cohort.",
            "- **Supporting Comparison Cohort (`Non-Canceled Records`):** All rows with `Delivery Status != \"Shipping canceled\"`. Reported separately for reconciliation with Phase 3 and never mixed into primary KPI denominators.",
            "- **Canceled Records (`Delivery Status == \"Shipping canceled\"`):** Excluded from primary KPIs and reported separately (cancellation % always uses **all records** of the corresponding group as denominator).",
            "- **Duration Difference:** `duration_diff = Days for shipping (real) - Days for shipment (scheduled)` (`< 0`: Early, `= 0`: Exact On Time, `> 0`: Delayed).",
            "",
            "---",
            "",
            "## KPI 1 — On-Time Delivery Rate (%)",
            "",
            "- **Type:** Standard descriptive record-level delivery indicator (adapted to COMPLETE-status cohort).",
            "- **Business Purpose:** Measures the share of primary eligible records delivered on or before the scheduled shipping duration.",
            "- **Formula:** `(Count(duration_diff <= 0) / Total Eligible Records) × 100`",
            "- **Numerator:** Eligible records with `duration_diff < 0` (Early) **plus** `duration_diff == 0` (Exact On Time).",
            "- **Denominator:** Total primary eligible records (`COMPLETE` and non-canceled).",
            "- **Treatment of Early / Delayed / Canceled:** Early counted as meeting schedule; Delayed (`duration_diff > 0`) excluded from numerator (retained in denominator); Canceled excluded from both.",
            "- **Grouping Dimensions:** Overall, Shipping Mode, Order Region, Market, Customer Segment.",
            "- **Known Limitations:** Record-level only; excludes non-COMPLETE statuses (`CLOSED`, `PENDING`, `PROCESSING`, etc.); no calendar date/SLA timestamps exist.",
            "",
            "## KPI 2 — Average Delivery Delay (Days)",
            "",
            "- **Type:** Standard descriptive duration metric (positive delay subset).",
            "- **Business Purpose:** Quantifies the average magnitude of schedule overrun among records that actually exceeded their scheduled duration.",
            "- **Formula:** `Mean(duration_diff)` across eligible records where `duration_diff > 0`.",
            "- **Numerator:** Sum of positive `duration_diff` values (`duration_diff > 0`) in eligible cohort.",
            "- **Denominator:** Count of delayed eligible records (`duration_diff > 0`).",
            "- **Treatment of Early / Delayed / Canceled:** Early and Exact On-Time records are excluded from this positive-delay average (a separate `overall_mean_signed_duration_diff_days` is provided across all eligible records); Canceled excluded.",
            "- **Grouping Dimensions:** Overall, Shipping Mode, Order Region, Market, Customer Segment.",
            "- **Known Limitations:** Discrete integer day values (`1` to `4` days in this dataset) hide intra-day variance.",
            "",
            "## KPI 3 — Late Delivery Risk Ratio (%)",
            "",
            "- **Type:** Source-supplied binary flag ratio (**not** an independent prediction or future delay probability).",
            "- **Business Purpose:** Tracks the percentage of primary eligible records flagged `Late_delivery_risk == 1` in the source dataset and audits agreement with `duration_diff > 0`.",
            "- **Formula:** `(Count(Late_delivery_risk == 1) / Total Eligible Records) × 100`",
            "- **Numerator:** Eligible records with `Late_delivery_risk == 1`.",
            "- **Denominator:** Total primary eligible records.",
            "- **Treatment of Early / Delayed / Canceled:** Canceled excluded from primary cohort (note: Phase 2/3 showed all canceled records carry `Late_delivery_risk == 0`, including `4,423` with `duration_diff > 0`).",
            "- **Grouping Dimensions:** Overall primary eligible cohort (`COMPLETE` & non-canceled) and supporting overall non-canceled reference cohort only. Separate grouped source-risk-ratio columns are not generated; grouped tables report duration-based delayed rates because the source risk flag is redundant with duration-based delay in the verified non-canceled dataset.",
            "- **Known Limitations:** Redundant with duration-based delay rate inside non-canceled cohorts (`0` disagreements verified); must **not** be interpreted as a predictive model score or probability.",
            "",
            "## KPI 4 — Shipping Mode Efficiency Index",
            "",
            "- **Type:** **Project-defined comparative index** (not an externally standardized industry metric).",
            "- **Business Purpose:** Ranks shipping modes on a `0–100` scale reflecting normalized positive-delay burden per eligible record (higher = lower normalized positive-delay burden).",
            "- **Formula:** `100 × (1 − Total Positive Delay Days_mode / (Eligible Records_mode × Global Max Positive Delay Days))`",
            "  where `Total Positive Delay Days_mode = Sum(max(duration_diff, 0))` for eligible records in that mode, and `Global Max Positive Delay Days` is computed dynamically from the primary eligible cohort.",
            "- **Edge-Case Convention:** Empty mode → undefined (`None`/`NaN`). If no positive delay exists in the entire primary cohort (`global_max == 0`), index is defined as `100.0` (`NO_POSITIVE_DELAY_BASELINE`).",
            "- **Treatment of Early / Delayed / Canceled:** Early records contribute `0` positive delay days (reducing delay burden per eligible record); Delayed records contribute their positive `duration_diff`; Canceled records excluded (reported separately as `canceled_pct_of_all_mode_records` using **all records** in the mode).",
            "- **Grouping Dimensions:** `Shipping Mode`.",
            "- **Known Limitations:** Sensitive to the common maximum positive-delay normalizer; descriptive only (does not imply causation).",
            "",
            "## KPI 5 — Regional Delay Index",
            "",
            "- **Type:** **Project-defined comparative index** (not an externally standardized industry metric).",
            "- **Business Purpose:** Benchmarks each region's (and supporting market/segment's) delayed-record rate against the overall primary eligible cohort (`100` = cohort average; `>100` = higher delay rate; `<100` = lower delay rate).",
            "- **Formula:** `(Group Delayed Record Rate / Overall Primary Cohort Delayed Rate) × 100`",
            "- **Numerator:** Group delayed eligible records / group eligible records (`× 100`).",
            "- **Denominator:** Overall primary eligible delayed records / overall primary eligible records (`× 100`).",
            f"- **Sample-Size Flagging:** Groups with fewer than `{min_region_sample}` eligible records are retained (never dropped) and flagged `LOW_VOLUME`.",
            "- **Edge-Case Convention:** If overall delayed rate is `0` or a group has `0` eligible records, index is left undefined (`None`/`NaN`) instead of dividing by zero.",
            "- **Treatment of Early / Delayed / Canceled:** Early and On Time are in the group denominator; Delayed in both numerator and denominator; Canceled excluded.",
            "- **Grouping Dimensions:** `Order Region` (primary), plus supporting `Market` and `Customer Segment` tables.",
            "- **Known Limitations:** Does not use `Latitude`/`Longitude` due to previously documented US/PR geocoding anomalies; small-volume groups may show unstable index values.",
            "",
        ]
    )


def generate_kpi_validation_report_markdown(
    cohorts: dict[str, Any],
    reconciliation_df: pd.DataFrame,
    kpi_summary_df: pd.DataFrame,
    group_tables: dict[str, pd.DataFrame],
    min_region_sample: int = DEFAULT_MIN_SAMPLE_THRESHOLD,
) -> str:
    """Create ``kpi_validation_report.md`` auditing cohorts, denominators, and sums."""
    val = cohorts["validation"]
    elig_df = cohorts["eligible_df"]
    nc_df = cohorts["non_canceled_df"]
    can_df = cohorts["canceled_df"]
    elig_n = len(elig_df)

    otd_p = calculate_on_time_delivery_rate(elig_df)
    delay_p = calculate_average_delivery_delay(elig_df)
    risk_p = calculate_late_delivery_risk_ratio(elig_df)

    checks: list[dict[str, Any]] = []

    def _chk(name: str, expected: Any, actual: Any, passed: bool) -> None:
        checks.append(
            {
                "check": name,
                "expected": expected,
                "actual": actual,
                "status": "PASS" if passed else "FAIL",
            }
        )

    _chk(
        "No canceled records in primary eligible cohort",
        0,
        int(elig_df["is_canceled"].sum()),
        int(elig_df["is_canceled"].sum()) == 0,
    )
    _chk(
        "All primary eligible records have Order Status == COMPLETE",
        elig_n,
        int((elig_df["Order Status"] == PRIMARY_ORDER_STATUS).sum()),
        int((elig_df["Order Status"] == PRIMARY_ORDER_STATUS).sum()) == elig_n,
    )
    _chk(
        "Early + On-Time Exact + Delayed == Eligible Records",
        elig_n,
        otd_p["early_count"] + otd_p["on_time_exact_count"] + otd_p["delayed_count"],
        otd_p["early_count"] + otd_p["on_time_exact_count"] + otd_p["delayed_count"] == elig_n,
    )
    _chk(
        "Reconciliation table sum == Total Dataset Records",
        val["rows"],
        int(reconciliation_df["record_count"].sum()),
        int(reconciliation_df["record_count"].sum()) == val["rows"],
    )
    _chk(
        "Reconciliation primary_eligible_record_count sum == Eligible Cohort",
        elig_n,
        int(reconciliation_df["primary_eligible_record_count"].sum()),
        int(reconciliation_df["primary_eligible_record_count"].sum()) == elig_n,
    )
    _chk(
        "Reconciliation invalid_duration_excluded_count sum == Invalid Duration Rows",
        cohorts["invalid_duration_rows_excluded"],
        int(reconciliation_df["invalid_duration_excluded_count"].sum()),
        int(reconciliation_df["invalid_duration_excluded_count"].sum())
        == cohorts["invalid_duration_rows_excluded"],
    )
    _chk(
        "Primary eligible + Non-COMPLETE NC + Canceled == Total",
        val["rows"],
        elig_n + (len(nc_df) - elig_n) + len(can_df),
        elig_n + (len(nc_df) - elig_n) + len(can_df) == val["rows"],
    )
    for label, gdf in group_tables.items():
        gsum = int(gdf["eligible_records"].sum())
        _chk(f"Group sum matches eligible cohort ({label})", elig_n, gsum, gsum == elig_n)
        dsum = int(gdf["delayed_eligible"].sum())
        _chk(
            f"Group delayed sum matches primary delayed ({label})",
            otd_p["delayed_count"],
            dsum,
            dsum == otd_p["delayed_count"],
        )

    low_vol_regions = group_tables["regional"][group_tables["regional"]["is_low_volume_group"]]

    lines: list[str] = [
        "# Phase 4 — KPI Validation & Reconciliation Report",
        "",
        "**Project:** Delivery Performance, Delay Risk, and Logistics Efficiency Analysis in Global Supply Chain Operations  ",
        "**Developer:** Nitin  ",
        f"**Primary Eligible Cohort (`COMPLETE` & Non-Canceled):** `{elig_n:,}` records (`{_safe_pct(elig_n, val['rows'], 2):.2f}%` of `{val['rows']:,}` total records)  ",
        f"**Supporting Non-Canceled Reference Cohort:** `{len(nc_df):,}` records (`{_safe_pct(len(nc_df), val['rows'], 2):.2f}%`)  ",
        f"**Canceled Records Excluded from Primary Cohort:** `{len(can_df):,}` records (`{_safe_pct(len(can_df), val['rows'], 2):.2f}%`)",
        "",
        "## 1. Automated Baseline Verification",
        "",
        "| Baseline Check | Computed Value |",
        "| --- | --- |",
        f"| Total records | {val['rows']:,} |",
        f"| Total columns | {val['columns']} |",
        f"| Non-canceled records | {val['non_canceled_records']:,} |",
        f"| Canceled records | {val['canceled_records']:,} |",
        f"| `Late_delivery_risk == 1` (all records) | {val['late_delivery_risk_1']:,} |",
        f"| Early (`duration_diff < 0`, all records) | {val['negative_duration_diff']:,} |",
        f"| On Time (`duration_diff == 0`, all records) | {val['zero_duration_diff']:,} |",
        f"| Delayed (`duration_diff > 0`, all records) | {val['positive_duration_diff']:,} |",
        f"| `Customer Zipcode` dtype | `{val['zip_dtype']}` |",
        f"| Invalid/non-finite duration rows excluded | {cohorts['invalid_duration_rows_excluded']} |",
        "",
        "## 2. Cohort Reconciliation (`Order Status` × `Delivery Status`)",
        "",
        _md_table(reconciliation_df),
        "",
        "## 3. Denominator & Sum Reconciliation Checks",
        "",
        _md_table(pd.DataFrame(checks)),
        "",
        "## 4. `Late_delivery_risk` Consistency Check (Primary Cohort)",
        "",
        f"- `Late_delivery_risk == 1` count: `{risk_p['numerator_risk_1']:,} / {risk_p['denominator']:,}` (`{risk_p['late_delivery_risk_ratio_pct']:.4f}%`)",
        f"- `duration_diff > 0` count: `{risk_p['delayed_by_duration_count']:,} / {risk_p['denominator']:,}` (`{risk_p['delayed_by_duration_pct']:.4f}%`)",
        f"- Agreements: `{risk_p['risk_vs_duration_agreements']:,}` | Disagreements: `{risk_p['risk_vs_duration_disagreements']:,}`",
        f"- Identical to duration-based delayed indicator: **`{risk_p['identical_to_duration_delay']}`**",
        "- Interpretation: Source-supplied `Late_delivery_risk` is redundant with `duration_diff > 0` inside this eligible cohort and must **not** be treated as an independent prediction or future delay probability.",
        "",
        "## 5. Primary KPI Snapshot",
        "",
        _md_table(kpi_summary_df),
        "",
        "## 6. Low-Volume Group Flags",
        "",
        f"- Configured minimum eligible-record threshold: **`{min_region_sample}`**",
        f"- Low-volume `Order Region` groups (`eligible_records < {min_region_sample}`): **`{len(low_vol_regions)}`**",
        "",
        "## 7. Known Limitations",
        "",
        "- Record-level metrics only; no verified unique `Shipment ID`, `Order ID`, or `Order Item ID` exists.",
        "- No usable order/shipping/delivery date columns exist (no time-series KPIs).",
        "- `Latitude`/`Longitude` are excluded from regional analytics due to previously documented US/PR geocoding anomalies.",
        "- KPI-4 (Shipping Mode Efficiency Index) and KPI-5 (Regional Delay Index) are project-defined comparative indices.",
        f"- Overall global maximum positive delay in primary eligible cohort: **`{delay_p['max_positive_delay_days']}` days**.",
        "",
    ]
    return "\n".join(lines)


def run_phase4_kpi_pipeline(
    input_path: str | Path | None = None,
    output_dir: str | Path | None = None,
    min_region_sample: int = DEFAULT_MIN_SAMPLE_THRESHOLD,
) -> dict[str, Any]:
    """Execute the full reproducible Phase 4 KPI & analytical engine pipeline."""
    out_dir = ensure_directory(output_dir or DEFAULT_PHASE4_DIR)

    df, encoding_used = load_kpi_dataset(input_path)
    cohorts = build_kpi_cohorts(df)
    reconciliation_df = build_cohort_reconciliation(cohorts["all_df"])
    group_tables = generate_group_kpi_tables(cohorts, min_region_sample=min_region_sample)
    kpi_summary_df = generate_kpi_summary(
        cohorts=cohorts,
        shipping_df=group_tables["shipping_mode"],
        regional_df=group_tables["regional"],
    )

    csv_map: dict[str, pd.DataFrame] = {
        "kpi_summary.csv": kpi_summary_df,
        "cohort_reconciliation.csv": reconciliation_df,
        "shipping_mode_kpis.csv": group_tables["shipping_mode"],
        "regional_kpis.csv": group_tables["regional"],
        "market_kpis.csv": group_tables["market"],
        "customer_segment_kpis.csv": group_tables["customer_segment"],
    }
    saved_csvs: list[str] = []
    for filename, table in csv_map.items():
        path_out = out_dir / filename
        table.to_csv(path_out, index=False, encoding="utf-8")
        saved_csvs.append(to_relative_display_path(path_out))

    defs_path = out_dir / "kpi_definitions.md"
    defs_path.write_text(
        generate_kpi_definitions_markdown(min_region_sample=min_region_sample),
        encoding="utf-8",
    )

    val_report_path = out_dir / "kpi_validation_report.md"
    val_report_path.write_text(
        generate_kpi_validation_report_markdown(
            cohorts=cohorts,
            reconciliation_df=reconciliation_df,
            kpi_summary_df=kpi_summary_df,
            group_tables=group_tables,
            min_region_sample=min_region_sample,
        ),
        encoding="utf-8",
    )

    return {
        "encoding_used": encoding_used,
        "cohorts": cohorts,
        "reconciliation_df": reconciliation_df,
        "kpi_summary_df": kpi_summary_df,
        "group_tables": group_tables,
        "csv_paths": saved_csvs,
        "definitions_path": to_relative_display_path(defs_path),
        "validation_report_path": to_relative_display_path(val_report_path),
    }


def main() -> None:
    """CLI entry point for running the Phase 4 KPI engine from the project root."""
    result = run_phase4_kpi_pipeline()
    cohorts = result["cohorts"]
    elig = cohorts["eligible_df"]
    otd = calculate_on_time_delivery_rate(elig)
    delay = calculate_average_delivery_delay(elig)
    risk = calculate_late_delivery_risk_ratio(elig)

    print("Phase 4 KPI pipeline completed successfully.")
    print(f"Encoding used: {result['encoding_used']}")
    print(f"Primary eligible cohort (COMPLETE & non-canceled): {len(elig):,}")
    print(f"KPI-1 On-Time Delivery Rate: {otd['on_time_delivery_rate_pct']:.4f}% ({otd['on_time_or_early_count']:,} / {otd['denominator']:,})")
    print(f"KPI-2 Avg Positive Delay:    {delay['avg_positive_delay_days']:.4f} days (n={delay['delayed_records_count']:,})")
    print(f"KPI-3 Late Risk Ratio:       {risk['late_delivery_risk_ratio_pct']:.4f}% ({risk['numerator_risk_1']:,} / {risk['denominator']:,})")
    print(f"CSVs written: {len(result['csv_paths'])} | Docs written: 2")


if __name__ == "__main__":
    main()

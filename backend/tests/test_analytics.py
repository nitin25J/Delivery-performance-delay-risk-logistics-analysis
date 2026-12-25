"""Unit tests for Phase 4 Delivery KPIs and Analytical Engine (backend/src/analytics.py)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from backend.src.analytics import (
    build_cohort_reconciliation,
    build_kpi_cohorts,
    calculate_average_delivery_delay,
    calculate_late_delivery_risk_ratio,
    calculate_on_time_delivery_rate,
    calculate_regional_delay_index,
    calculate_shipping_mode_efficiency,
    run_phase4_kpi_pipeline,
)


def _sample_kpi_df() -> pd.DataFrame:
    """Create a manually-worked synthetic fixture for exact formula verification.

    Primary eligible records (Order Status == 'COMPLETE' & Delivery Status != 'Shipping canceled'):
    - Row 0: Standard Class | North | real=2, sched=4 -> diff=-2 (Early)   | risk=0
    - Row 1: Standard Class | North | real=4, sched=4 -> diff=0  (On Time) | risk=0
    - Row 2: First Class    | South | real=3, sched=1 -> diff=+2 (Delayed) | risk=1
    - Row 3: First Class    | South | real=5, sched=1 -> diff=+4 (Delayed) | risk=1

    Excluded rows:
    - Row 4: CLOSED         | North | real=6, sched=4 -> diff=+2 (Non-COMPLETE non-canceled!)
    - Row 5: CANCELED       | South | real=5, sched=2 -> diff=+3 (Shipping canceled, risk=0)

    Hand-worked Primary Eligible KPIs (n=4):
    - Early=1 (25%), Exact On Time=1 (25%), Delayed=2 (50%), OTD Rate=2/4=50%
    - Positive delays: [2, 4] -> Avg=3.0d, Median=3.0d, Max=4.0d, Total=6.0d
    - Overall signed mean diff: (-2 + 0 + 2 + 4) / 4 = 1.0d
    - Late Delivery Risk Ratio: 2/4 = 50% (0 disagreements)
    - Global Max Positive Delay: 4.0d
    - Shipping Mode Efficiency Index:
        Standard Class: elig=2, total_pos=0 -> 100 * (1 - 0 / (2*4)) = 100.0
        First Class:    elig=2, total_pos=6 -> 100 * (1 - 6 / (2*4)) = 25.0
    - Regional Delay Index (overall delay rate = 50%):
        North: elig=2, delayed=0 -> rate=0%   -> index = (0 / 50) * 100 = 0.0
        South: elig=2, delayed=2 -> rate=100% -> index = (100 / 50) * 100 = 200.0
    """
    return pd.DataFrame(
        {
            "Days for shipping (real)": [2, 4, 3, 5, 6, 5],
            "Days for shipment (scheduled)": [4, 4, 1, 1, 4, 2],
            "Delivery Status": [
                "Advance shipping",
                "Shipping on time",
                "Late delivery",
                "Late delivery",
                "Late delivery",
                "Shipping canceled",
            ],
            "Late_delivery_risk": [0, 0, 1, 1, 1, 0],
            "Order Status": [
                "COMPLETE",
                "COMPLETE",
                "COMPLETE",
                "COMPLETE",
                "CLOSED",
                "CANCELED",
            ],
            "Shipping Mode": [
                "Standard Class",
                "Standard Class",
                "First Class",
                "First Class",
                "Standard Class",
                "First Class",
            ],
            "Order Region": ["North", "North", "South", "South", "North", "South"],
            "Order Country": ["USA", "USA", "Brazil", "Brazil", "USA", "Brazil"],
            "Market": ["USCA", "USCA", "LATAM", "LATAM", "USCA", "LATAM"],
            "Customer Segment": [
                "Consumer",
                "Corporate",
                "Consumer",
                "Home Office",
                "Consumer",
                "Corporate",
            ],
            "Customer Zipcode": pd.Series(
                ["00725", "06034", "91732", "78240", "01002", "00901"],
                dtype="string",
            ),
        }
    )


def test_primary_cohort_excludes_canceled_and_non_complete() -> None:
    cohorts = build_kpi_cohorts(_sample_kpi_df())
    assert len(cohorts["all_df"]) == 6
    assert len(cohorts["non_canceled_df"]) == 5
    assert len(cohorts["canceled_df"]) == 1
    # Only COMPLETE & non-canceled rows qualify (CLOSED must be excluded!)
    assert len(cohorts["eligible_df"]) == 4
    assert (cohorts["eligible_df"]["Order Status"] == "COMPLETE").all()
    assert (~cohorts["eligible_df"]["is_canceled"]).all()

    recon = build_cohort_reconciliation(cohorts["all_df"])
    assert int(recon["record_count"].sum()) == 6
    closed_row = recon[recon["order_status"] == "CLOSED"].iloc[0]
    assert bool(closed_row["included_in_primary_kpi_cohort"]) is False
    canceled_row = recon[recon["order_status"] == "CANCELED"].iloc[0]
    assert bool(canceled_row["included_in_primary_kpi_cohort"]) is False


def test_cohort_reconciliation_excludes_non_finite_durations() -> None:
    df = _sample_kpi_df().copy()
    # Make one COMPLETE, non-canceled row have a non-finite actual duration (inf)
    # Row 2 and Row 3 are both COMPLETE + Late delivery; invalidating Row 2 creates a mixed group.
    df["Days for shipping (real)"] = df["Days for shipping (real)"].astype(float)
    df.loc[2, "Days for shipping (real)"] = np.inf
    cohorts = build_kpi_cohorts(df)

    assert cohorts["invalid_duration_rows_excluded"] == 1
    assert len(cohorts["eligible_df"]) == 3
    assert 2 not in cohorts["eligible_df"].index

    recon = build_cohort_reconciliation(cohorts["all_df"])
    assert int(recon["record_count"].sum()) == 6
    assert int(recon["primary_eligible_record_count"].sum()) == 3
    assert int(recon["invalid_duration_excluded_count"].sum()) == 1

    mixed_row = recon[
        (recon["order_status"] == "COMPLETE")
        & (recon["delivery_status"] == "Late delivery")
    ].iloc[0]
    assert mixed_row["record_count"] == 2
    assert mixed_row["primary_eligible_record_count"] == 1
    assert mixed_row["invalid_duration_excluded_count"] == 1
    assert mixed_row["cohort_classification"] == (
        "Mixed: Valid Primary Eligible & Excluded Invalid Duration"
    )
    assert bool(mixed_row["included_in_primary_kpi_cohort"]) is True

    # Verify all-invalid COMPLETE status combination is marked excluded
    df_all_invalid = _sample_kpi_df().copy()
    df_all_invalid["Days for shipment (scheduled)"] = df_all_invalid[
        "Days for shipment (scheduled)"
    ].astype(float)
    df_all_invalid.loc[1, "Days for shipment (scheduled)"] = np.inf
    recon_all_inv = build_cohort_reconciliation(build_kpi_cohorts(df_all_invalid)["all_df"])
    inv_row = recon_all_inv[
        (recon_all_inv["order_status"] == "COMPLETE")
        & (recon_all_inv["delivery_status"] == "Shipping on time")
    ].iloc[0]
    assert inv_row["primary_eligible_record_count"] == 0
    assert inv_row["invalid_duration_excluded_count"] == 1
    assert inv_row["cohort_classification"] == (
        "Excluded: Invalid Duration (COMPLETE & Non-Canceled)"
    )
    assert bool(inv_row["included_in_primary_kpi_cohort"]) is False


def test_on_time_delivery_rate_counts_early_correctly() -> None:
    cohorts = build_kpi_cohorts(_sample_kpi_df())
    otd = calculate_on_time_delivery_rate(cohorts["eligible_df"])
    assert otd["denominator"] == 4
    assert otd["early_count"] == 1
    assert otd["on_time_exact_count"] == 1
    assert otd["on_time_or_early_count"] == 2
    assert otd["delayed_count"] == 2
    assert otd["early_pct"] == 25.0
    assert otd["on_time_exact_pct"] == 25.0
    assert otd["on_time_delivery_rate_pct"] == 50.0
    assert otd["delayed_rate_pct"] == 50.0
    assert otd["pct_sum_check"] == 100.0


def test_average_positive_delivery_delay_hand_worked() -> None:
    cohorts = build_kpi_cohorts(_sample_kpi_df())
    delay = calculate_average_delivery_delay(cohorts["eligible_df"])
    assert delay["eligible_records"] == 4
    assert delay["delayed_records_count"] == 2
    assert delay["avg_positive_delay_days"] == 3.0
    assert delay["median_positive_delay_days"] == 3.0
    assert delay["max_positive_delay_days"] == 4.0
    assert delay["total_positive_delay_days"] == 6.0
    assert delay["overall_mean_signed_duration_diff_days"] == 1.0


def test_late_delivery_risk_ratio_and_consistency() -> None:
    cohorts = build_kpi_cohorts(_sample_kpi_df())
    risk = calculate_late_delivery_risk_ratio(cohorts["eligible_df"])
    assert risk["numerator_risk_1"] == 2
    assert risk["denominator"] == 4
    assert risk["late_delivery_risk_ratio_pct"] == 50.0
    assert risk["risk_vs_duration_disagreements"] == 0
    assert risk["identical_to_duration_delay"] is True
    assert risk["is_independent_prediction"] is False

    # Confirm disagreements are accurately detected when risk flag differs
    df_disagree = _sample_kpi_df()
    df_disagree.loc[0, "Late_delivery_risk"] = 1
    risk_dis = calculate_late_delivery_risk_ratio(build_kpi_cohorts(df_disagree)["eligible_df"])
    assert risk_dis["risk_vs_duration_disagreements"] == 1
    assert risk_dis["identical_to_duration_delay"] is False


def test_shipping_mode_efficiency_index_hand_worked() -> None:
    cohorts = build_kpi_cohorts(_sample_kpi_df())
    modes = calculate_shipping_mode_efficiency(
        cohorts["all_df"], cohorts["eligible_df"], cohorts["non_canceled_df"]
    ).set_index("Shipping Mode")

    assert modes.loc["Standard Class", "total_mode_records"] == 3
    assert modes.loc["Standard Class", "canceled_records"] == 0
    assert modes.loc["Standard Class", "canceled_pct_of_all_mode_records"] == 0.0
    assert modes.loc["Standard Class", "eligible_records"] == 2
    assert modes.loc["Standard Class", "total_positive_delay_days_eligible"] == 0.0
    assert modes.loc["Standard Class", "shipping_mode_efficiency_index"] == 100.0

    assert modes.loc["First Class", "total_mode_records"] == 3
    assert modes.loc["First Class", "canceled_records"] == 1
    assert modes.loc["First Class", "canceled_pct_of_all_mode_records"] == pytest.approx(33.3333, abs=0.001)
    assert modes.loc["First Class", "eligible_records"] == 2
    assert modes.loc["First Class", "total_positive_delay_days_eligible"] == 6.0
    assert modes.loc["First Class", "global_max_positive_delay_days"] == 4.0
    assert modes.loc["First Class", "shipping_mode_efficiency_index"] == 25.0


def test_regional_delay_index_and_low_volume_flag() -> None:
    cohorts = build_kpi_cohorts(_sample_kpi_df())
    reg = calculate_regional_delay_index(
        cohorts["all_df"],
        cohorts["eligible_df"],
        group_col="Order Region",
        min_eligible_records=30,
        non_canceled_df=cohorts["non_canceled_df"],
    ).set_index("Order Region")

    assert reg.loc["South", "eligible_records"] == 2
    assert reg.loc["South", "delayed_rate_pct_eligible"] == 100.0
    assert reg.loc["South", "regional_delay_index"] == 200.0
    assert bool(reg.loc["South", "is_low_volume_group"]) is True
    assert reg.loc["South", "sample_size_flag"] == "LOW_VOLUME"

    assert reg.loc["North", "eligible_records"] == 2
    assert reg.loc["North", "delayed_rate_pct_eligible"] == 0.0
    assert reg.loc["North", "regional_delay_index"] == 0.0
    assert bool(reg.loc["North", "is_low_volume_group"]) is True

    # Threshold=2 should classify both regions as ADEQUATE
    reg_ok = calculate_regional_delay_index(
        cohorts["all_df"], cohorts["eligible_df"], min_eligible_records=2
    )
    assert (~reg_ok["is_low_volume_group"]).all()


def test_division_by_zero_and_no_positive_delay_handling() -> None:
    df_no_delay = _sample_kpi_df()
    df_no_delay["Days for shipping (real)"] = 2
    df_no_delay["Days for shipment (scheduled)"] = 4
    df_no_delay["Late_delivery_risk"] = 0
    cohorts = build_kpi_cohorts(df_no_delay)

    delay = calculate_average_delivery_delay(cohorts["eligible_df"])
    assert delay["delayed_records_count"] == 0
    assert delay["avg_positive_delay_days"] is None

    modes = calculate_shipping_mode_efficiency(cohorts["all_df"], cohorts["eligible_df"])
    assert (modes["shipping_mode_efficiency_index"] == 100.0).all()
    assert (modes["efficiency_index_status"] == "NO_POSITIVE_DELAY_BASELINE").all()

    reg = calculate_regional_delay_index(cohorts["all_df"], cohorts["eligible_df"])
    assert reg["regional_delay_index"].isna().all()
    assert (reg["index_status"] == "UNDEFINED_ZERO_OVERALL_DELAY_RATE").all()


def test_empty_cohort_and_empty_group_handling() -> None:
    cohorts = build_kpi_cohorts(_sample_kpi_df())
    empty_elig = cohorts["eligible_df"].iloc[0:0].copy()

    otd = calculate_on_time_delivery_rate(empty_elig)
    assert otd["denominator"] == 0
    assert otd["on_time_delivery_rate_pct"] is None

    delay = calculate_average_delivery_delay(empty_elig)
    assert delay["avg_positive_delay_days"] is None

    risk = calculate_late_delivery_risk_ratio(empty_elig)
    assert risk["late_delivery_risk_ratio_pct"] is None

    # Mode present in all_df (canceled-only) but empty in eligible_df
    modes = calculate_shipping_mode_efficiency(cohorts["all_df"], empty_elig)
    assert modes["shipping_mode_efficiency_index"].isna().all()
    assert (modes["efficiency_index_status"] == "UNDEFINED_EMPTY_GROUP").all()

    reg = calculate_regional_delay_index(cohorts["all_df"], empty_elig)
    assert reg["regional_delay_index"].isna().all()
    assert (reg["index_status"] == "UNDEFINED_EMPTY_GROUP").all()


def test_missing_columns_and_invalid_risk_values_raise() -> None:
    with pytest.raises(ValueError, match="Missing required EDA columns"):
        build_kpi_cohorts(_sample_kpi_df().drop(columns=["Order Status"]))

    df_nan_risk = _sample_kpi_df()
    df_nan_risk["Late_delivery_risk"] = df_nan_risk["Late_delivery_risk"].astype(float)
    df_nan_risk.loc[0, "Late_delivery_risk"] = np.nan
    with pytest.raises(ValueError, match="unexpected missing values"):
        build_kpi_cohorts(df_nan_risk)

    df_bad_risk = _sample_kpi_df()
    df_bad_risk.loc[0, "Late_delivery_risk"] = 3
    with pytest.raises(ValueError, match="only"):
        build_kpi_cohorts(df_bad_risk)


def test_phase4_pipeline_reproducibility_and_outputs(tmp_path: Path) -> None:
    raw_csv = tmp_path / "cleaned_fixture.csv"
    _sample_kpi_df().to_csv(raw_csv, index=False)

    out_a = tmp_path / "run_a"
    out_b = tmp_path / "run_b"

    res_a = run_phase4_kpi_pipeline(input_path=raw_csv, output_dir=out_a)
    res_b = run_phase4_kpi_pipeline(input_path=raw_csv, output_dir=out_b)

    assert len(res_a["csv_paths"]) == 6
    expected_files = (
        "kpi_definitions.md",
        "kpi_validation_report.md",
        "kpi_summary.csv",
        "cohort_reconciliation.csv",
        "shipping_mode_kpis.csv",
        "regional_kpis.csv",
        "market_kpis.csv",
        "customer_segment_kpis.csv",
    )
    for fname in expected_files:
        assert (out_a / fname).is_file()
        assert (out_a / fname).read_text(encoding="utf-8") == (
            out_b / fname
        ).read_text(encoding="utf-8")

    # Verify KPI-4 summary row does not display a single cohort denominator
    summary_df = pd.read_csv(out_a / "kpi_summary.csv", keep_default_na=False)
    kpi4_row = summary_df[summary_df["kpi_id"] == "KPI-4"].iloc[0]
    assert kpi4_row["numerator"] == ""
    assert kpi4_row["denominator"] == ""
    assert "shipping_mode_kpis.csv" in kpi4_row["notes"]

    # Privacy check: verify ALL six ZIP values from fixture never leak into any output
    all_fixture_zips = _sample_kpi_df()["Customer Zipcode"].tolist()
    assert len(all_fixture_zips) == 6
    for fname in expected_files:
        text = (out_a / fname).read_text(encoding="utf-8")
        for zip_val in all_fixture_zips:
            assert zip_val not in text, f"ZIP value {zip_val} leaked in {fname}"

"""Focused unit tests for Phase 5 shared dashboard helpers (frontend/dashboard_utils.py)."""

from __future__ import annotations

import pandas as pd
import pytest

from backend.src.analytics import load_kpi_dataset
from frontend.dashboard_utils import (
    apply_dashboard_filters,
    compute_dashboard_bundle,
    ensure_no_pii_columns,
    fmt_index,
    format_total_and_avg_delay_label,
    get_filter_options,
)


def _sample_df() -> pd.DataFrame:
    """Synthetic fixture mirroring the cleaned dataset schema."""
    return pd.DataFrame(
        {
            "Days for shipping (real)": [2, 4, 3, 6, 5, 5],
            "Days for shipment (scheduled)": [4, 4, 2, 2, 4, 2],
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
                "Second Class",
                "Standard Class",
                "Second Class",
            ],
            "Order Region": ["South Asia", "South Asia", "Caribbean", "Western Europe", "South Asia", "Caribbean"],
            "Order Country": ["India", "India", "Cuba", "France", "India", "Cuba"],
            "Market": ["Pacific Asia", "Pacific Asia", "LATAM", "Europe", "Pacific Asia", "LATAM"],
            "Customer Segment": ["Consumer", "Corporate", "Consumer", "Home Office", "Consumer", "Corporate"],
            "Customer Zipcode": pd.Series(
                ["00725", "06034", "91732", "78240", "01002", "00901"], dtype="string"
            ),
            "Customer Fname": ["Ana", "Bob", "Cara", "Dan", "Eve", "Fay"],
        }
    )


def test_filter_options_and_apply_filters() -> None:
    df = _sample_df()
    opts = get_filter_options(df)
    assert opts["shipping_modes"] == ["First Class", "Second Class", "Standard Class"]
    assert opts["segments"] == ["Consumer", "Corporate", "Home Office"]

    filtered = apply_dashboard_filters(
        df,
        markets=["Pacific Asia"],
        regions=["South Asia"],
        shipping_modes=["Standard Class"],
        segments=["Consumer", "Corporate"],
    )
    assert len(filtered) == 3  # includes CLOSED row; excluded later by Phase 4 cohort
    assert (filtered["Market"] == "Pacific Asia").all()


def test_empty_filter_returns_safe_empty_bundle() -> None:
    df = _sample_df()
    empty_df = apply_dashboard_filters(df, markets=[])
    assert len(empty_df) == 0

    bundle = compute_dashboard_bundle(empty_df, is_filtered=True)
    assert bundle["is_empty_filter"] is True
    assert bundle["is_empty_eligible"] is True
    assert bundle["eligible_count"] == 0
    assert bundle["cancellation_rate_pct"] is None
    assert bundle["otd"]["on_time_delivery_rate_pct"] is None
    assert bundle["delay"]["avg_positive_delay_days"] is None
    assert bundle["risk"]["late_delivery_risk_ratio_pct"] is None


def test_filtered_bundle_recalculates_phase4_benchmarks_dynamically() -> None:
    df = _sample_df()

    # Full fixture: max positive delay = 4 (Row 3: 6-2=4), delayed rate = 2/4 = 50%
    full_bundle = compute_dashboard_bundle(df, is_filtered=False)
    assert full_bundle["eligible_count"] == 4
    assert full_bundle["global_max_positive_delay_days"] == 4.0
    assert full_bundle["overall_cohort_delay_rate_pct"] == 50.0

    # Filter to LATAM only: only Row 2 eligible (3-2=+1) and Row 5 canceled
    latam = apply_dashboard_filters(df, markets=["LATAM"])
    latam_bundle = compute_dashboard_bundle(latam, is_filtered=True)
    assert latam_bundle["eligible_count"] == 1
    assert latam_bundle["canceled_count"] == 1
    assert latam_bundle["cancellation_rate_pct"] == 50.0
    assert latam_bundle["global_max_positive_delay_days"] == 1.0
    assert latam_bundle["overall_cohort_delay_rate_pct"] == 100.0


def test_ensure_no_pii_columns_blocks_restricted_fields() -> None:
    df = _sample_df()
    with pytest.raises(ValueError, match="restricted PII/coordinate columns"):
        ensure_no_pii_columns(df)

    bundle = compute_dashboard_bundle(df)
    for table in bundle["group_tables"].values():
        ensure_no_pii_columns(table)
    ensure_no_pii_columns(bundle["reconciliation_df"])


def test_unfiltered_real_dataset_matches_approved_phase4_kpis() -> None:
    df, _ = load_kpi_dataset()
    assert pd.api.types.is_string_dtype(df["Customer Zipcode"])
    assert df["Customer Zipcode"].str.len().eq(5).all()

    bundle = compute_dashboard_bundle(df, is_filtered=False)
    assert bundle["eligible_count"] == 59491
    assert bundle["otd"]["on_time_delivery_rate_pct"] == 42.514
    assert bundle["otd"]["delayed_rate_pct"] == 57.486
    assert bundle["delay"]["avg_positive_delay_days"] == 1.5969
    assert bundle["risk"]["late_delivery_risk_ratio_pct"] == 57.486

    ship = bundle["group_tables"]["shipping_mode"]
    assert round(ship["shipping_mode_efficiency_index"].min(), 4) == 51.3213
    assert round(ship["shipping_mode_efficiency_index"].max(), 4) == 88.1163

    reg = bundle["group_tables"]["regional"]
    assert round(reg["regional_delay_index"].min(), 4) == 94.326
    assert round(reg["regional_delay_index"].max(), 4) == 106.1378

    # Confirm zero PII columns in every aggregate table
    for table in bundle["group_tables"].values():
        ensure_no_pii_columns(table)
    ensure_no_pii_columns(bundle["reconciliation_df"])


def test_delay_index_nan_labels_format_as_na() -> None:
    series = pd.Series([102.345, float("nan"), None, 95.1])
    labels = [f"{v:.2f}" if pd.notna(v) else "N/A" for v in series]
    assert labels == ["102.34", "N/A", "N/A", "95.10"]
    assert all(lbl.lower() != "nan" for lbl in labels)
    assert fmt_index(float("nan"), 2) == "N/A"
    assert fmt_index(None, 2) == "N/A"
    assert fmt_index(102.345, 2) == "102.34"


def test_canceled_disagreement_formula_covers_both_directions() -> None:
    can_df = pd.DataFrame(
        {
            "duration_diff": [2, -1, 3, 0],
            "Late_delivery_risk": [0, 1, 1, 0],
        }
    )
    can_disagree = int(
        ((can_df["duration_diff"] > 0) != (can_df["Late_delivery_risk"] == 1)).sum()
    )
    # Row 0 (diff>0, risk=0) and Row 1 (diff<=0, risk=1) disagree; Rows 2 & 3 agree
    assert can_disagree == 2
    assert len(can_df) - can_disagree == 2


def test_format_total_and_avg_delay_label_handles_missing_avg() -> None:
    assert format_total_and_avg_delay_label(28303.0, 1.5915) == "28,303d<br>(avg 1.59d)"
    assert format_total_and_avg_delay_label(0.0, float("nan")) == "0d<br>(No delayed records)"
    assert format_total_and_avg_delay_label(0.0, None) == "0d<br>(No delayed records)"
    assert "avg 0.00d" not in format_total_and_avg_delay_label(0.0, float("nan"))


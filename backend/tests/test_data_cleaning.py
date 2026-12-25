"""Unit tests for Phase 2 data profiling, validation, and cleaning helpers."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from backend.src.data_cleaning import (
    add_delivery_validation_flags,
    analyze_missing_values,
    clean_logistics_data,
    detect_duplicates,
    handle_missing_and_shifted_records,
    run_phase2_pipeline,
    standardize_text_columns,
    validate_dataset,
    validate_delivery_data,
)
from backend.src.utils import format_zip_code, normalize_whitespace


def _sample_logistics_df() -> pd.DataFrame:
    """Build a small representative fixture mirroring real schema quirks."""
    return pd.DataFrame(
        {
            "Days for shipping (real)": [6, 4, 5, 2],
            "Days for shipment (scheduled)": [4, 4, 2, 2],
            "Benefit per order": [50.0, -10.0, 20.0, 15.0],
            "Sales per customer": [100.0, 90.0, 80.0, 60.0],
            "Delivery Status": [
                "Late delivery",
                "Shipping on time",
                "Shipping canceled",
                "Shipping on time",
            ],
            "Late_delivery_risk": [1, 0, 0, 0],
            "Category Id": [13, 37, 9, 9],
            "Category Name": ["Electronics", "Electronics", "As Seen on  TV!", "Baby "],
            "Customer Id": [1, 2, 3, 4],
            "Customer Fname": ["Ana", "Bob", "Zena", "Dan"],
            "Customer Lname": ["Smith", None, "Elliott", "Lee"],
            "Customer Street": ["123 Main  St ", "45 Oak Rd", "El Monte", "8 Pine Ave"],
            "Customer City": ["Miami", "Caguas", "CA", "Austin"],
            "Customer State": ["FL", "PR", "91732", "TX"],
            "Customer Country": ["EE. UU.", "Puerto Rico", "EE. UU.", "EE. UU."],
            "Customer Zipcode": [33101.0, 725.0, float("nan"), 73301.0],
            "Department Name": ["Health and Beauty ", "Golf", "Golf", "Golf"],
            "Latitude": [25.76, 18.23, 34.07, 30.26],
            "Longitude": [-80.19, -66.04, 118.03, -97.74],
            "Market": ["USCA", "LATAM", "USCA", "USCA"],
            "Order Region": ["South of  USA ", "Caribbean", "West of USA ", "US Center "],
            "Order Status": ["COMPLETE", "COMPLETE", "CANCELED", "COMPLETE"],
            "Shipping Mode": ["Standard Class", "Standard Class", "Second Class", "Second Class"],
            "Customer Segment": ["Consumer", "Corporate", "Home Office", "Consumer"],
            "Order Item Discount": [10.0, 10.0, 0.0, 0.0],
            "Order Item Discount Rate": [0.09, 0.10, 0.0, 0.0],
            "Order Item Product Price": [55.0, 100.0, 80.0, 60.0],
            "Order Item Profit Ratio": [0.5, -0.111, 0.25, 0.25],
            "Order Item Quantity": [2, 1, 1, 1],
            "Order Item Total": [100.0, 90.0, 80.0, 60.0],
            "Order Profit Per Order": [50.0, -10.0, 20.0, 15.0],
            "Order Customer Id": [1, 2, 3, 4],
            "Product Price": [55.0, 100.0, 80.0, 60.0],
            "Sales": [110.0, 100.0, 80.0, 60.0],
        }
    )


def test_normalize_whitespace_preserves_missing() -> None:
    s = pd.Series(["South of  USA ", "  US Center  ", None, "Caribbean"])
    cleaned = normalize_whitespace(s)
    assert cleaned.iloc[0] == "South of USA"
    assert cleaned.iloc[1] == "US Center"
    assert pd.isna(cleaned.iloc[2])
    assert cleaned.iloc[3] == "Caribbean"


def test_format_zip_code_zero_pads_and_preserves_missing() -> None:
    s = pd.Series([725.0, 6034.0, 91732.0, float("nan")])
    formatted = format_zip_code(s, width=5)
    assert formatted.iloc[0] == "00725"
    assert formatted.iloc[1] == "06034"
    assert formatted.iloc[2] == "91732"
    assert pd.isna(formatted.iloc[3])


def test_analyze_missing_values_counts_and_percentages() -> None:
    df = _sample_logistics_df()
    result = analyze_missing_values(df).set_index("column")
    assert result.loc["Customer Lname", "missing_count"] == 1
    assert result.loc["Customer Lname", "missing_pct"] == 25.0
    assert result.loc["Customer Zipcode", "missing_count"] == 1
    assert result.loc["Sales", "missing_count"] == 0


def test_detect_duplicates_identifies_exact_rows() -> None:
    df = _sample_logistics_df()
    df_with_dup = pd.concat([df, df.iloc[[0]]], ignore_index=True)

    dup_info = detect_duplicates(df_with_dup)
    assert dup_info["exact_duplicate_rows"] == 1
    assert dup_info["rows_in_duplicate_groups"] == 2


def test_handle_missing_and_shifted_records_repairs_without_data_loss() -> None:
    df = _sample_logistics_df()
    cleaned, summary = handle_missing_and_shifted_records(df)

    assert len(cleaned) == len(df)
    assert summary["shifted_address_rows_repaired"] == 1
    assert summary["missing_lname_filled_unknown"] == 1
    assert summary["remaining_missing_zipcode"] == 0

    # Shifted row 2 restored properly without inventing street name
    assert cleaned.loc[2, "Customer Street"] == "Unknown"
    assert cleaned.loc[2, "Customer City"] == "El Monte"
    assert cleaned.loc[2, "Customer State"] == "CA"
    assert cleaned.loc[2, "Customer Zipcode"] == "91732"
    assert bool(cleaned.loc[2, "customer_address_repaired"]) is True

    # Leading zero preserved for Puerto Rico ZIP code
    assert cleaned.loc[1, "Customer Zipcode"] == "00725"

    # Missing last name filled without inventing a name
    assert cleaned.loc[1, "Customer Lname"] == "Unknown"
    assert bool(cleaned.loc[1, "missing_customer_lname"]) is True


def test_standardize_text_columns_normalizes_order_region() -> None:
    df = _sample_logistics_df()
    cleaned, changes = standardize_text_columns(df)

    assert cleaned["Order Region"].tolist() == [
        "South of USA",
        "Caribbean",
        "West of USA",
        "US Center",
    ]
    assert changes["Order Region"] == 3
    assert cleaned.loc[2, "Category Name"] == "As Seen on TV!"


def test_validate_delivery_data_flags_canceled_discrepancy_without_overwrite() -> None:
    df = _sample_logistics_df()
    validation = validate_delivery_data(df)

    assert validation["canceled_shipments_count"] == 1
    assert validation["canceled_with_real_gt_scheduled_and_risk_0"] == 1
    assert validation["non_canceled_duration_vs_risk_conflicts"] == 0

    flagged = add_delivery_validation_flags(df)
    assert flagged.loc[2, "Late_delivery_risk"] == 0
    assert bool(flagged.loc[2, "is_canceled_shipment"]) is True
    assert bool(flagged.loc[2, "canceled_late_duration_flag"]) is True
    assert flagged.loc[2, "shipping_days_diff"] == 3


def test_validate_dataset_detects_geocoding_and_category_issues() -> None:
    df = _sample_logistics_df()
    checks = {item["check"]: item for item in validate_dataset(df)}

    assert checks["US/PR rows with Longitude > 0 (geocoding anomaly)"]["invalid_count"] == 1
    assert checks["US/PR rows with Longitude > 0 (geocoding anomaly)"]["status"] == "UNRESOLVED"
    assert checks["Category Name mapped to multiple Category Ids"]["invalid_count"] == 2
    assert checks["Customer State non-2-letter code"]["invalid_count"] == 1


def test_clean_logistics_data_is_reproducible_and_deduplicates() -> None:
    df = _sample_logistics_df()
    df_with_dup = pd.concat([df, df.iloc[[0]]], ignore_index=True)

    cleaned_a, summary_a = clean_logistics_data(df_with_dup)
    cleaned_b, summary_b = clean_logistics_data(df_with_dup)

    assert summary_a["original_rows"] == 5
    assert summary_a["duplicates_removed"] == 1
    assert summary_a["final_rows"] == 4
    assert summary_a == summary_b
    pd.testing.assert_frame_equal(cleaned_a, cleaned_b)


def test_run_phase2_pipeline_writes_outputs(tmp_path: Path) -> None:
    raw_csv = tmp_path / "raw.csv"
    _sample_logistics_df().to_csv(raw_csv, index=False)

    out_processed = tmp_path / "processed" / "cleaned_logistics.csv"
    out_quality = tmp_path / "reports" / "data_quality_report.csv"
    out_profile = tmp_path / "reports" / "data_profile.txt"

    result = run_phase2_pipeline(
        input_path=raw_csv,
        processed_path=out_processed,
        quality_report_path=out_quality,
        profile_report_path=out_profile,
    )

    assert out_processed.is_file()
    assert out_quality.is_file()
    assert out_profile.is_file()
    assert result["cleaning_summary"]["final_rows"] == 4
    assert "PHASE 2 DATA PROFILE REPORT" in out_profile.read_text(encoding="utf-8")

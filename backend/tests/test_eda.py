"""Unit tests for Phase 3 Exploratory Data Analysis (backend/src/eda.py)."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from backend.src.eda import (
    analyze_customer_segments,
    analyze_delay_risk,
    analyze_delivery_distribution,
    analyze_markets,
    analyze_regions,
    analyze_shipping_modes,
    compute_summary_statistics,
    inspect_unit_of_observation,
    load_cleaned_dataset,
    prepare_eda_frame,
    run_phase3_eda,
    validate_eda_input,
)


def _sample_eda_df() -> pd.DataFrame:
    """Create a synthetic representative DataFrame for unit testing."""
    return pd.DataFrame(
        {
            "Days for shipping (real)": [2, 4, 6, 5, 0, 3],
            "Days for shipment (scheduled)": [4, 4, 4, 2, 0, 2],
            "Delivery Status": [
                "Advance shipping",
                "Shipping on time",
                "Late delivery",
                "Shipping canceled",
                "Shipping on time",
                "Late delivery",
            ],
            "Late_delivery_risk": [0, 0, 1, 0, 0, 1],
            "Order Status": [
                "COMPLETE",
                "CLOSED",
                "COMPLETE",
                "CANCELED",
                "COMPLETE",
                "PROCESSING",
            ],
            "Shipping Mode": [
                "Standard Class",
                "Standard Class",
                "Standard Class",
                "Second Class",
                "Same Day",
                "Second Class",
            ],
            "Order Region": [
                "South Asia",
                "South Asia",
                "Western Europe",
                "Western Europe",
                "Caribbean",
                "Caribbean",
            ],
            "Order Country": [
                "India",
                "India",
                "France",
                "France",
                "Cuba",
                "Cuba",
            ],
            "Market": [
                "Pacific Asia",
                "Pacific Asia",
                "Europe",
                "Europe",
                "LATAM",
                "LATAM",
            ],
            "Customer Segment": [
                "Consumer",
                "Corporate",
                "Home Office",
                "Consumer",
                "Corporate",
                "Consumer",
            ],
            "Customer Zipcode": pd.Series(
                ["00725", "06034", "91732", "00901", "78240", "01002"],
                dtype="string",
            ),
            "Customer Id": [10, 10, 20, 20, 30, 30],
        }
    )


def test_duration_diff_calculation() -> None:
    eda_df = prepare_eda_frame(_sample_eda_df())
    assert eda_df["duration_diff"].tolist() == [-2, 0, 2, 3, 0, 1]


def test_duration_classification_early_ontime_delayed() -> None:
    eda_df = prepare_eda_frame(_sample_eda_df())
    assert eda_df["duration_class"].tolist() == [
        "Early",
        "On Time",
        "Delayed",
        "Delayed",
        "On Time",
        "Delayed",
    ]


def test_canceled_record_separation() -> None:
    eda_df = prepare_eda_frame(_sample_eda_df())
    assert int(eda_df["is_canceled"].sum()) == 1
    assert int((~eda_df["is_canceled"]).sum()) == 5

    stats = compute_summary_statistics(eda_df)
    nc_pos = stats[
        (stats["scope"] == "Non-Canceled Records")
        & (stats["metric"] == "positive_delay_days (duration_diff > 0)")
    ].iloc[0]
    assert nc_pos["count"] == 2
    assert nc_pos["mean"] == 1.5

    dist = analyze_delivery_distribution(eda_df)
    nc_delayed = dist[
        (dist["dimension"] == "duration_class")
        & (dist["scope"] == "Non-Canceled Records")
        & (dist["category"] == "Delayed")
    ].iloc[0]
    assert nc_delayed["record_count"] == 2
    assert nc_delayed["denominator"] == 5
    assert nc_delayed["percentage"] == 40.0


def test_risk_vs_duration_comparison() -> None:
    eda_df = prepare_eda_frame(_sample_eda_df())
    risk = analyze_delay_risk(eda_df)

    assert risk["non_canceled_disagreements"] == 0
    assert risk["canceled_delayed_risk0_count"] == 1
    # Original Late_delivery_risk column untouched
    assert eda_df.loc[3, "Late_delivery_risk"] == 0


def test_shipping_mode_aggregation() -> None:
    eda_df = prepare_eda_frame(_sample_eda_df())
    modes = analyze_shipping_modes(eda_df).set_index("Shipping Mode")

    assert modes.loc["Standard Class", "total_records"] == 3
    assert modes.loc["Standard Class", "non_canceled_records"] == 3
    assert modes.loc["Standard Class", "delayed_non_canceled"] == 1
    assert modes.loc["Standard Class", "delayed_pct_non_canceled"] == pytest.approx(33.33, abs=0.01)

    assert modes.loc["Second Class", "total_records"] == 2
    assert modes.loc["Second Class", "canceled_records"] == 1
    assert modes.loc["Second Class", "non_canceled_records"] == 1
    assert modes.loc["Second Class", "delayed_pct_non_canceled"] == 100.0
    assert modes.loc["Second Class", "canceled_pct_of_total"] == 50.0


def test_regional_aggregation() -> None:
    eda_df = prepare_eda_frame(_sample_eda_df())
    reg_df, country_df, combined_df = analyze_regions(eda_df)

    assert set(reg_df["Order Region"]) == {"South Asia", "Western Europe", "Caribbean"}
    assert set(country_df["Order Country"]) == {"India", "France", "Cuba"}
    assert set(combined_df["geography_level"]) == {"Order Region", "Order Country"}
    we = reg_df.set_index("Order Region").loc["Western Europe"]
    assert we["canceled_records"] == 1
    assert we["non_canceled_records"] == 1
    assert we["delayed_pct_non_canceled"] == 100.0


def test_market_aggregation() -> None:
    eda_df = prepare_eda_frame(_sample_eda_df())
    mkt = analyze_markets(eda_df).set_index("Market")

    assert mkt.loc["Europe", "delayed_pct_non_canceled"] == 100.0
    assert mkt.loc["LATAM", "delayed_pct_non_canceled"] == 50.0
    assert mkt.loc["Pacific Asia", "delayed_pct_non_canceled"] == 0.0


def test_customer_segment_aggregation() -> None:
    eda_df = prepare_eda_frame(_sample_eda_df())
    seg = analyze_customer_segments(eda_df).set_index("Customer Segment")

    assert seg.loc["Consumer", "total_records"] == 3
    assert seg.loc["Consumer", "canceled_records"] == 1
    assert seg.loc["Consumer", "non_canceled_records"] == 2
    assert seg.loc["Consumer", "delayed_pct_non_canceled"] == 50.0
    assert seg.loc["Corporate", "delayed_pct_non_canceled"] == 0.0
    assert seg.loc["Home Office", "delayed_pct_non_canceled"] == 100.0


def test_missing_required_columns_raises() -> None:
    df = _sample_eda_df().drop(columns=["Shipping Mode"])
    with pytest.raises(ValueError, match="Missing required EDA columns"):
        validate_eda_input(df)


def test_non_canceled_order_status_distribution() -> None:
    eda_df = prepare_eda_frame(_sample_eda_df())
    dist = analyze_delivery_distribution(eda_df)
    nc_os = dist[
        (dist["dimension"] == "Order Status")
        & (dist["scope"] == "Non-Canceled Records")
    ].set_index("category")

    assert nc_os.loc["COMPLETE", "record_count"] == 3
    assert nc_os.loc["COMPLETE", "denominator"] == 5
    assert nc_os.loc["COMPLETE", "percentage"] == 60.0
    assert nc_os.loc["CLOSED", "record_count"] == 1
    assert nc_os.loc["PROCESSING", "record_count"] == 1
    assert "CANCELED" not in nc_os.index


def test_inspect_unit_of_observation_rejects_non_order_ids() -> None:
    df = _sample_eda_df().copy()
    # Add unique non-shipment IDs (must NOT qualify as shipment/order/order item)
    df["Category Id"] = list(range(len(df)))
    df["Department Id"] = list(range(100, 100 + len(df)))
    info = inspect_unit_of_observation(df)
    assert info["has_verified_shipment_id"] is False
    assert info["has_verified_order_id"] is False
    assert info["has_verified_order_item_id"] is False
    assert info["has_verified_shipment_or_order_id"] is False
    assert info["recommended_unit_term"] == "record"


def test_inspect_unit_of_observation_shipment_identifiers() -> None:
    for col_name in ("Shipment ID", "Tracking ID", "Tracking Number"):
        df = _sample_eda_df().copy()
        df[col_name] = [f"TRK-{i}" for i in range(len(df))]
        info = inspect_unit_of_observation(df)
        assert info["has_verified_shipment_id"] is True
        assert info["has_verified_order_id"] is False
        assert info["has_verified_order_item_id"] is False
        assert info["recommended_unit_term"] == "shipment"

        # Non-unique shipment identifier must NOT verify shipment unit
        df_dup = df.copy()
        df_dup.loc[1, col_name] = df_dup.loc[0, col_name]
        info_dup = inspect_unit_of_observation(df_dup)
        assert info_dup["has_verified_shipment_id"] is False
        assert info_dup["recommended_unit_term"] == "record"


def test_inspect_unit_of_observation_order_id_not_shipment() -> None:
    df = _sample_eda_df().copy()
    df["Order ID"] = [f"ORD-{i}" for i in range(len(df))]
    info = inspect_unit_of_observation(df)
    assert info["has_verified_order_id"] is True
    assert info["has_verified_shipment_id"] is False
    assert info["has_verified_order_item_id"] is False
    assert info["has_verified_shipment_or_order_id"] is True
    assert info["recommended_unit_term"] == "order"

    # Non-unique Order ID must fall back to record
    df_dup = df.copy()
    df_dup.loc[1, "Order ID"] = df_dup.loc[0, "Order ID"]
    info_dup = inspect_unit_of_observation(df_dup)
    assert info_dup["has_verified_order_id"] is False
    assert info_dup["recommended_unit_term"] == "record"


def test_inspect_unit_of_observation_order_item_id_separate() -> None:
    df = _sample_eda_df().copy()
    df["Order Item ID"] = [f"ITEM-{i}" for i in range(len(df))]
    info = inspect_unit_of_observation(df)
    assert info["has_verified_order_item_id"] is True
    assert info["has_verified_shipment_id"] is False
    assert info["has_verified_order_id"] is False
    assert info["has_verified_shipment_or_order_id"] is False
    assert info["recommended_unit_term"] == "order item"

    # Non-unique Order Item ID must fall back to record
    df_dup = df.copy()
    df_dup.loc[1, "Order Item ID"] = df_dup.loc[0, "Order Item ID"]
    info_dup = inspect_unit_of_observation(df_dup)
    assert info_dup["has_verified_order_item_id"] is False
    assert info_dup["recommended_unit_term"] == "record"


def test_inspect_unit_of_observation_rejects_null_and_blank_ids() -> None:
    # Unique Shipment ID with one NaN must NOT verify shipment
    df_nan = _sample_eda_df().copy()
    df_nan["Shipment ID"] = [f"SHP-{i}" for i in range(len(df_nan))]
    df_nan.loc[2, "Shipment ID"] = float("nan")
    info_nan = inspect_unit_of_observation(df_nan)
    assert info_nan["has_verified_shipment_id"] is False
    assert info_nan["recommended_unit_term"] == "record"

    # Unique Order ID with one empty string must NOT verify order
    df_empty = _sample_eda_df().copy()
    df_empty["Order ID"] = [f"ORD-{i}" for i in range(len(df_empty))]
    df_empty.loc[0, "Order ID"] = ""
    info_empty = inspect_unit_of_observation(df_empty)
    assert info_empty["has_verified_order_id"] is False
    assert info_empty["recommended_unit_term"] == "record"

    # Unique Order Item ID with one whitespace-only value must NOT verify order item
    df_ws = _sample_eda_df().copy()
    df_ws["Order Item ID"] = [f"ITEM-{i}" for i in range(len(df_ws))]
    df_ws.loc[1, "Order Item ID"] = "   \t "
    info_ws = inspect_unit_of_observation(df_ws)
    assert info_ws["has_verified_order_item_id"] is False
    assert info_ws["recommended_unit_term"] == "record"


def test_late_delivery_risk_missing_value_raises() -> None:
    df_nan_risk = _sample_eda_df()
    df_nan_risk["Late_delivery_risk"] = df_nan_risk["Late_delivery_risk"].astype(float)
    df_nan_risk.loc[1, "Late_delivery_risk"] = float("nan")
    with pytest.raises(ValueError, match="unexpected missing values"):
        validate_eda_input(df_nan_risk)


def test_invalid_dtypes_and_risk_values_raise() -> None:
    df_bad_dur = _sample_eda_df()
    df_bad_dur["Days for shipping (real)"] = df_bad_dur["Days for shipping (real)"].astype(str)
    with pytest.raises(TypeError, match="must be numeric"):
        validate_eda_input(df_bad_dur)

    df_bad_risk = _sample_eda_df()
    df_bad_risk.loc[0, "Late_delivery_risk"] = 2
    with pytest.raises(ValueError, match="only"):
        validate_eda_input(df_bad_risk)

    df_bad_zip = _sample_eda_df()
    df_bad_zip["Customer Zipcode"] = df_bad_zip["Customer Zipcode"].astype(int)
    with pytest.raises(TypeError, match="preserved as string"):
        validate_eda_input(df_bad_zip)


def test_zip_code_string_preservation_on_load(tmp_path: Path) -> None:
    csv_path = tmp_path / "zip_test.csv"
    _sample_eda_df().to_csv(csv_path, index=False)

    loaded, _ = load_cleaned_dataset(csv_path)
    assert pd.api.types.is_string_dtype(loaded["Customer Zipcode"])
    assert loaded.loc[0, "Customer Zipcode"] == "00725"
    assert loaded.loc[1, "Customer Zipcode"] == "06034"


def test_eda_pipeline_reproducibility_and_outputs(tmp_path: Path) -> None:
    csv_path = tmp_path / "input.csv"
    _sample_eda_df().to_csv(csv_path, index=False)

    out_a = tmp_path / "run_a"
    out_b = tmp_path / "run_b"

    res_a = run_phase3_eda(input_path=csv_path, output_dir=out_a)
    res_b = run_phase3_eda(input_path=csv_path, output_dir=out_b)

    assert len(res_a["csv_paths"]) == 7
    assert len(res_a["figure_paths"]) == 12
    assert (out_a / "eda_report.md").is_file()

    for csv_name in (
        "summary_statistics.csv",
        "delivery_distribution.csv",
        "delay_risk_analysis.csv",
        "shipping_mode_analysis.csv",
        "regional_analysis.csv",
        "market_analysis.csv",
        "customer_segment_analysis.csv",
    ):
        assert (out_a / csv_name).read_text(encoding="utf-8") == (
            out_b / csv_name
        ).read_text(encoding="utf-8")

    # Confirm no Customer Id or ZIP code values leaked into CSVs or report
    report_text = (out_a / "eda_report.md").read_text(encoding="utf-8")
    assert "00725" not in report_text
    assert "06034" not in report_text
    # Confirm non-canceled terminology and absence of misleading completed-delivery phrasing
    assert "non-canceled record-level analysis" in report_text.lower()
    assert "completed-delivery" not in report_text.lower()
    assert "completed/non-canceled" not in report_text.lower()

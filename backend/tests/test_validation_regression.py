"""Phase 6 regression tests covering dataset integrity, persistence, and zero-delay scenarios."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd
import pytest

from backend.src.analytics import (
    build_cohort_reconciliation,
    build_kpi_cohorts,
    calculate_average_delivery_delay,
    calculate_late_delivery_risk_ratio,
    calculate_on_time_delivery_rate,
    generate_group_kpi_tables,
    load_kpi_dataset,
)
from backend.src.data_cleaning import clean_logistics_data, detect_duplicates
from backend.src.data_loader import (
    DEFAULT_DATA_PATH,
    DEFAULT_PROCESSED_DATA_PATH,
    load_data_with_metadata,
)
from frontend.dashboard_utils import apply_dashboard_filters, compute_dashboard_bundle

EXPECTED_RAW_SHA256 = (
    "F0EB8308BBF8B80DF166CC3828B1EFB12956AC08BE0E99F71C8DDF811664F685"
)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


@pytest.mark.skipif(not DEFAULT_DATA_PATH.is_file(), reason="Local raw CSV unavailable")
def test_raw_dataset_sha256_and_encoding_integrity() -> None:
    assert _sha256(DEFAULT_DATA_PATH) == EXPECTED_RAW_SHA256
    raw_df, encoding_used = load_data_with_metadata(DEFAULT_DATA_PATH)
    assert encoding_used == "cp1252"
    assert raw_df.shape == (180519, 40)
    assert detect_duplicates(raw_df)["exact_duplicate_rows"] == 0


@pytest.mark.skipif(
    not (DEFAULT_DATA_PATH.is_file() and DEFAULT_PROCESSED_DATA_PATH.is_file()),
    reason="Local raw or cleaned CSV unavailable",
)
def test_cleaning_pipeline_reproduces_cleaned_dataset() -> None:
    raw_df, _ = load_data_with_metadata(DEFAULT_DATA_PATH)
    recleaned_df, _ = clean_logistics_data(raw_df)
    cleaned_df, clean_enc = load_kpi_dataset(DEFAULT_PROCESSED_DATA_PATH)

    assert clean_enc == "utf-8"
    assert cleaned_df.shape == (180519, 45)
    assert int(cleaned_df.isna().sum().sum()) == 0
    assert pd.api.types.is_string_dtype(cleaned_df["Customer Zipcode"])
    assert cleaned_df["Customer Zipcode"].str.len().eq(5).all()
    assert list(recleaned_df.columns) == list(cleaned_df.columns)
    assert len(recleaned_df) == len(cleaned_df)

    for col in cleaned_df.columns:
        if pd.api.types.is_float_dtype(cleaned_df[col]):
            assert (recleaned_df[col] - cleaned_df[col]).abs().fillna(0).le(1e-9).all(), col
        else:
            assert (recleaned_df[col].astype(str) == cleaned_df[col].astype(str)).all(), col


@pytest.mark.skipif(not DEFAULT_PROCESSED_DATA_PATH.is_file(), reason="Local cleaned CSV unavailable")
def test_phase4_full_dataset_regression_and_reconciliation() -> None:
    df, _ = load_kpi_dataset(DEFAULT_PROCESSED_DATA_PATH)
    cohorts = build_kpi_cohorts(df)
    recon = build_cohort_reconciliation(cohorts["all_df"])
    otd = calculate_on_time_delivery_rate(cohorts["eligible_df"])
    delay = calculate_average_delivery_delay(cohorts["eligible_df"])
    risk = calculate_late_delivery_risk_ratio(cohorts["eligible_df"])
    groups = generate_group_kpi_tables(cohorts)

    assert len(cohorts["eligible_df"]) == 59491
    assert len(cohorts["non_canceled_df"]) == 172765
    assert len(cohorts["canceled_df"]) == 7754
    assert int(recon["record_count"].sum()) == 180519
    assert int(recon["primary_eligible_record_count"].sum()) == 59491
    assert int(recon["invalid_duration_excluded_count"].sum()) == 0
    assert otd["on_time_delivery_rate_pct"] == 42.514
    assert otd["delayed_rate_pct"] == 57.486
    assert delay["avg_positive_delay_days"] == 1.5969
    assert risk["late_delivery_risk_ratio_pct"] == 57.486
    assert risk["risk_vs_duration_disagreements"] == 0

    ship = groups["shipping_mode"]
    assert round(ship["shipping_mode_efficiency_index"].min(), 4) == 51.3213
    assert round(ship["shipping_mode_efficiency_index"].max(), 4) == 88.1163
    for _, row in ship.iterrows():
        expected_can_pct = round(row["canceled_records"] / row["total_mode_records"] * 100.0, 4)
        assert row["canceled_pct_of_all_mode_records"] == expected_can_pct

    reg = groups["regional"]
    assert round(reg["regional_delay_index"].min(), 4) == 94.326
    assert round(reg["regional_delay_index"].max(), 4) == 106.1378


@pytest.mark.skipif(not DEFAULT_PROCESSED_DATA_PATH.is_file(), reason="Local cleaned CSV unavailable")
def test_zero_delay_segment_regression_real_dataset() -> None:
    from streamlit.testing.v1 import AppTest

    df, _ = load_kpi_dataset(DEFAULT_PROCESSED_DATA_PATH)
    sub = apply_dashboard_filters(
        df, regions=["Central Africa"], shipping_modes=["Same Day"]
    )
    bundle = compute_dashboard_bundle(sub, is_filtered=True)
    seg = bundle["group_tables"]["customer_segment"].set_index("Customer Segment")

    assert int(seg.loc["Home Office", "eligible_records"]) == 5
    assert int(seg.loc["Home Office", "delayed_eligible"]) == 0
    assert pd.isna(seg.loc["Home Office", "avg_positive_delay_days_eligible"])

    page5 = Path("frontend/pages/5_Customer_Segment_Analysis.py").resolve()
    at = AppTest.from_file(str(page5), default_timeout=30).run()
    at.sidebar.multiselect[1].set_value(["Central Africa"]).run()
    at.sidebar.multiselect[2].set_value(["Same Day"]).run()
    assert not at.exception
    assert not at.error

    chart_json = json.dumps([e.proto.spec for e in at.get("plotly_chart")])
    assert "No delayed records" in chart_json
    assert "avg 0.00d" not in chart_json


@pytest.mark.skipif(not DEFAULT_PROCESSED_DATA_PATH.is_file(), reason="Local cleaned CSV unavailable")
def test_filter_persistence_across_pages_and_reset() -> None:
    from streamlit.testing.v1 import AppTest

    page1 = Path("frontend/pages/1_Delivery_Overview.py").resolve()
    page3 = Path("frontend/pages/3_Shipping_Mode_Comparison.py").resolve()

    at = AppTest.from_file(str(page1), default_timeout=30).run()
    at.sidebar.multiselect[0].set_value(["USCA"]).run()
    at.switch_page(str(page3)).run()
    assert not at.exception
    assert not at.error
    assert at.sidebar.multiselect[0].value == ["USCA"]

    at.sidebar.button[0].click().run()
    assert not at.exception
    assert len(at.sidebar.multiselect[0].value) == 5

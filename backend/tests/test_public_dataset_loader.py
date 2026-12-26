"""Tests for Phase 7 Step 2 sanitized public dataset and unauthenticated URL loader."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch
from urllib.error import HTTPError, URLError

import pandas as pd
import pytest

from backend.src.analytics import (
    build_kpi_cohorts,
    calculate_average_delivery_delay,
    calculate_late_delivery_risk_ratio,
    calculate_on_time_delivery_rate,
    generate_group_kpi_tables,
)
from backend.src.data_loader import (
    DEFAULT_PUBLIC_DATASET_PATH,
    REQUIRED_PUBLIC_COLUMNS,
    load_public_dataset,
    validate_dataset_columns,
)
from frontend.dashboard_utils import load_dashboard_data_cached, load_dashboard_dataset_source

PROHIBITED_PII_COLUMNS: frozenset[str] = frozenset(
    {
        "Customer Fname",
        "Customer Lname",
        "Customer Street",
        "Customer City",
        "Customer State",
        "Customer Country",
        "Customer Zipcode",
        "Customer Id",
        "Order Customer Id",
        "Customer Email",
        "Customer Password",
        "Latitude",
        "Longitude",
        "Product Name",
    }
)


def _sample_public_csv_bytes() -> bytes:
    df = pd.DataFrame(
        {
            "Days for shipping (real)": [2, 5],
            "Days for shipment (scheduled)": [4, 2],
            "Delivery Status": ["Advance shipping", "Late delivery"],
            "Late_delivery_risk": [0, 1],
            "Order Status": ["COMPLETE", "COMPLETE"],
            "Shipping Mode": ["Standard Class", "Second Class"],
            "Order Region": ["South Asia", "Western Europe"],
            "Order Country": ["India", "France"],
            "Market": ["Pacific Asia", "Europe"],
            "Customer Segment": ["Consumer", "Corporate"],
        }
    )
    return df.to_csv(index=False).encode("utf-8")


def _mock_http_response(payload: bytes, status: int = 200) -> MagicMock:
    resp = MagicMock()
    resp.status = status
    resp.read.return_value = payload
    resp.__enter__.return_value = resp
    resp.__exit__.return_value = False
    return resp


def test_local_dashboard_source_loads_when_present() -> None:
    if not Path("dataset/processed/cleaned_logistics.csv").is_file():
        pytest.skip("Local cleaned CSV unavailable")
    df, source_mode = load_dashboard_dataset_source()
    assert source_mode == "local"
    assert df.shape == (180519, 45)
    assert pd.api.types.is_string_dtype(df["Customer Zipcode"])


def test_public_url_loader_parses_valid_unauthenticated_response() -> None:
    payload = _sample_public_csv_bytes()
    with patch("backend.src.data_loader.urlopen", return_value=_mock_http_response(payload)) as mock_open:
        df = load_public_dataset("https://example.org/data/cleaned_logistics_public.csv")
    assert mock_open.call_count == 1
    assert list(df.columns) == list(REQUIRED_PUBLIC_COLUMNS)
    assert len(df) == 2


def test_public_url_loader_validates_schema_and_detects_missing_columns() -> None:
    incomplete_csv = b"Order Region,Market\nSouth Asia,Pacific Asia\n"
    with patch("backend.src.data_loader.urlopen", return_value=_mock_http_response(incomplete_csv)):
        with pytest.raises(ValueError, match="missing required columns"):
            load_public_dataset("https://example.org/incomplete.csv")

    with pytest.raises(ValueError, match="missing required columns"):
        validate_dataset_columns(pd.DataFrame({"Market": ["USCA"]}))


def test_public_url_loader_handles_errors_cleanly() -> None:
    with pytest.raises(ValueError, match="Invalid public dataset URL"):
        load_public_dataset("ftp://example.org/file.csv")

    with pytest.raises(ValueError, match="Invalid public dataset URL"):
        load_public_dataset("not-a-url")

    with patch(
        "backend.src.data_loader.urlopen",
        side_effect=HTTPError("https://example.org/x.csv", 404, "Not Found", {}, None),
    ):
        with pytest.raises(RuntimeError, match="HTTP 404"):
            load_public_dataset("https://example.org/x.csv")

    with patch(
        "backend.src.data_loader.urlopen",
        side_effect=URLError("Name or service not known"),
    ):
        with pytest.raises(RuntimeError, match="Unable to download public dataset"):
            load_public_dataset("https://example.org/x.csv")

    with patch("backend.src.data_loader.urlopen", return_value=_mock_http_response(b"")):
        with pytest.raises(ValueError, match="empty"):
            load_public_dataset("https://example.org/empty.csv")


def test_cached_public_url_loader_does_not_redownload(monkeypatch: pytest.MonkeyPatch) -> None:
    load_dashboard_data_cached.clear()
    payload = _sample_public_csv_bytes()
    missing_path = Path("dataset/processed/__does_not_exist__.csv")
    monkeypatch.setattr("frontend.dashboard_utils.DEFAULT_PROCESSED_DATA_PATH", missing_path)

    with patch("backend.src.data_loader.urlopen", return_value=_mock_http_response(payload)) as mock_open:
        df1, mode1 = load_dashboard_data_cached("https://example.org/cached.csv")
        df2, mode2 = load_dashboard_data_cached("https://example.org/cached.csv")

    assert mode1 == "public_url"
    assert mode2 == "public_url"
    assert mock_open.call_count == 1
    pd.testing.assert_frame_equal(df1, df2)
    load_dashboard_data_cached.clear()


@pytest.mark.skipif(not DEFAULT_PUBLIC_DATASET_PATH.is_file(), reason="Public CSV not generated locally")
def test_public_dataset_has_no_pii_preserves_schema_and_matches_phase4_kpis() -> None:
    df = pd.read_csv(DEFAULT_PUBLIC_DATASET_PATH, encoding="utf-8")
    assert df.shape == (180519, 10)
    assert int(df.isna().sum().sum()) == 0
    assert PROHIBITED_PII_COLUMNS.isdisjoint(set(df.columns))
    validate_dataset_columns(df, REQUIRED_PUBLIC_COLUMNS)

    cohorts = build_kpi_cohorts(df)
    otd = calculate_on_time_delivery_rate(cohorts["eligible_df"])
    delay = calculate_average_delivery_delay(cohorts["eligible_df"])
    risk = calculate_late_delivery_risk_ratio(cohorts["eligible_df"])
    groups = generate_group_kpi_tables(cohorts)

    assert len(cohorts["eligible_df"]) == 59491
    assert otd["on_time_delivery_rate_pct"] == 42.514
    assert otd["delayed_rate_pct"] == 57.486
    assert delay["avg_positive_delay_days"] == 1.5969
    assert risk["late_delivery_risk_ratio_pct"] == 57.486

    ship = groups["shipping_mode"]
    assert round(ship["shipping_mode_efficiency_index"].min(), 4) == 51.3213
    assert round(ship["shipping_mode_efficiency_index"].max(), 4) == 88.1163

    reg = groups["regional"]
    assert round(reg["regional_delay_index"].min(), 4) == 94.326
    assert round(reg["regional_delay_index"].max(), 4) == 106.1378

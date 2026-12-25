"""Unit tests for data loading and safe saving utilities."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from backend.src.data_loader import (
    DEFAULT_DATA_PATH,
    get_data_path,
    load_data,
    load_data_with_metadata,
    save_dataframe,
)


def test_get_data_path_defaults_to_raw_dataset() -> None:
    assert get_data_path() == DEFAULT_DATA_PATH
    assert get_data_path().name == "APL_Logistics.csv"


def test_load_data_missing_file_raises() -> None:
    with pytest.raises(FileNotFoundError):
        load_data("dataset/raw/non_existent_file.csv")


def test_load_data_with_metadata_cp1252_fallback(tmp_path: Path) -> None:
    csv_path = tmp_path / "sample_cp1252.csv"
    csv_path.write_bytes("city,country\nCort\xe9s,Honduras\n".encode("cp1252"))

    df, encoding_used = load_data_with_metadata(csv_path)

    assert encoding_used == "cp1252"
    assert df.loc[0, "city"] == "Cortés"


def test_load_data_with_metadata_utf8(tmp_path: Path) -> None:
    csv_path = tmp_path / "sample_utf8.csv"
    csv_path.write_text("city,country\nMumbai,India\n", encoding="utf-8")

    df, encoding_used = load_data_with_metadata(csv_path)

    assert encoding_used == "utf-8"
    assert len(df) == 1


def test_save_dataframe_creates_parent_directories(tmp_path: Path) -> None:
    df = pd.DataFrame({"a": [1, 2], "b": ["x", "y"]})
    out_path = tmp_path / "nested" / "output.csv"

    saved = save_dataframe(df, out_path)

    assert saved == out_path.resolve()
    assert out_path.is_file()
    reloaded = pd.read_csv(out_path)
    pd.testing.assert_frame_equal(df, reloaded)


def test_save_dataframe_refuses_to_overwrite_raw_dataset() -> None:
    df = pd.DataFrame({"a": [1]})
    with pytest.raises(ValueError, match="Refusing to overwrite"):
        save_dataframe(df, DEFAULT_DATA_PATH)

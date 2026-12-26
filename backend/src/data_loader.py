"""Data loading and safe saving utilities for the logistics analytics project.

Provides Pandas-based helpers with automatic encoding fallback so real-world
CSV files containing non-UTF-8 characters load reliably without modifying the
original dataset.
"""

from __future__ import annotations

import io
import os
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

import pandas as pd

from backend.src.utils import ensure_directory, get_project_root, resolve_project_path

PROJECT_ROOT = get_project_root()
DEFAULT_DATA_PATH = resolve_project_path(Path("dataset") / "raw" / "APL_Logistics.csv")
DEFAULT_PROCESSED_DATA_PATH = resolve_project_path(
    Path("dataset") / "processed" / "cleaned_logistics.csv"
)
DEFAULT_PUBLIC_DATASET_PATH = resolve_project_path(
    Path("dataset") / "public" / "cleaned_logistics_public.csv"
)
PUBLIC_DATASET_URL_ENV_VAR = "PUBLIC_DATASET_URL"
DEFAULT_PUBLIC_DATASET_URL: str | None = (
    "https://huggingface.co/datasets/Nitin25j/"
    "delivery-performance-logistics-public-data/resolve/main/"
    "cleaned_logistics_public.csv"
)
FALLBACK_ENCODINGS: tuple[str, ...] = ("utf-8", "cp1252", "latin-1")
REQUIRED_PUBLIC_COLUMNS: tuple[str, ...] = (
    "Days for shipping (real)",
    "Days for shipment (scheduled)",
    "Delivery Status",
    "Late_delivery_risk",
    "Order Status",
    "Shipping Mode",
    "Order Region",
    "Order Country",
    "Market",
    "Customer Segment",
)


def get_data_path(filepath: str | Path | None = None) -> Path:
    """Resolve the dataset file path, defaulting to ``dataset/raw/APL_Logistics.csv``.

    Args:
        filepath: Optional custom path (relative to project root or absolute).

    Returns:
        Resolved ``Path`` pointing to the target dataset file.
    """
    return resolve_project_path(filepath) if filepath is not None else DEFAULT_DATA_PATH


def load_data_with_metadata(
    filepath: str | Path | None = None,
    encoding: str | None = None,
    **read_csv_kwargs: Any,
) -> tuple[pd.DataFrame, str]:
    """Load a CSV dataset and return both the DataFrame and encoding used.

    When ``encoding`` is not specified, encodings in ``FALLBACK_ENCODINGS`` are
    tried in order so non-UTF-8 bytes are decoded accurately.

    Args:
        filepath: Optional path to the CSV file. Defaults to
            ``dataset/raw/APL_Logistics.csv``.
        encoding: Optional explicit text encoding passed to ``pandas.read_csv``.
        **read_csv_kwargs: Additional keyword arguments forwarded to
            ``pandas.read_csv``.

    Returns:
        Tuple of ``(dataframe, encoding_used)``.

    Raises:
        FileNotFoundError: If the target CSV file does not exist.
        UnicodeDecodeError: If decoding fails with the specified encoding(s).
    """
    data_path = get_data_path(filepath)
    if not data_path.is_file():
        raise FileNotFoundError(
            f"Dataset not found at '{data_path}'. "
            "Ensure 'APL_Logistics.csv' is placed inside the 'dataset/raw/' directory."
        )

    if encoding is not None:
        return pd.read_csv(data_path, encoding=encoding, **read_csv_kwargs), encoding

    last_error: UnicodeDecodeError | None = None
    for candidate_encoding in FALLBACK_ENCODINGS:
        try:
            df = pd.read_csv(
                data_path, encoding=candidate_encoding, **read_csv_kwargs
            )
            return df, candidate_encoding
        except UnicodeDecodeError as exc:
            last_error = exc

    assert last_error is not None
    raise last_error


def load_data(
    filepath: str | Path | None = None,
    encoding: str | None = None,
    **read_csv_kwargs: Any,
) -> pd.DataFrame:
    """Load the raw logistics dataset into a Pandas DataFrame.

    Args:
        filepath: Optional path to the CSV file. Defaults to
            ``dataset/raw/APL_Logistics.csv``.
        encoding: Optional explicit text encoding passed to ``pandas.read_csv``.
        **read_csv_kwargs: Additional keyword arguments forwarded to
            ``pandas.read_csv``.

    Returns:
        Raw dataset as a ``pandas.DataFrame``.
    """
    df, _ = load_data_with_metadata(
        filepath=filepath, encoding=encoding, **read_csv_kwargs
    )
    return df


def save_dataframe(
    df: pd.DataFrame,
    filepath: str | Path,
    index: bool = False,
    encoding: str = "utf-8",
) -> Path:
    """Safely save a DataFrame to CSV without ever overwriting the raw dataset.

    Args:
        df: DataFrame to persist.
        filepath: Target output CSV path (relative to project root or absolute).
        index: Whether to write the DataFrame index. Defaults to ``False``.
        encoding: Output file encoding. Defaults to ``"utf-8"``.

    Returns:
        Resolved ``Path`` of the saved CSV file.

    Raises:
        ValueError: If ``filepath`` points to the original raw dataset.
    """
    output_path = resolve_project_path(filepath).resolve()
    if output_path == DEFAULT_DATA_PATH.resolve():
        raise ValueError(
            "Refusing to overwrite the original raw dataset at "
            f"'{DEFAULT_DATA_PATH}'."
        )

    ensure_directory(output_path.parent)
    df.to_csv(output_path, index=index, encoding=encoding)
    return output_path


def get_configured_public_dataset_url() -> str | None:
    """Return the configured unauthenticated public dataset URL, if any.

    Reads ``PUBLIC_DATASET_URL`` from the environment, falling back to
    ``DEFAULT_PUBLIC_DATASET_URL`` (``None`` until an actual public URL exists).
    """
    env_url = os.environ.get(PUBLIC_DATASET_URL_ENV_VAR, "").strip()
    if env_url:
        return env_url
    if DEFAULT_PUBLIC_DATASET_URL and DEFAULT_PUBLIC_DATASET_URL.strip():
        return DEFAULT_PUBLIC_DATASET_URL.strip()
    return None


def validate_dataset_columns(
    df: pd.DataFrame,
    required_columns: tuple[str, ...] = REQUIRED_PUBLIC_COLUMNS,
) -> None:
    """Raise ``ValueError`` if any required analytical column is missing."""
    missing = [col for col in required_columns if col not in df.columns]
    if missing:
        raise ValueError(
            f"Loaded dataset is missing required columns: {missing}"
        )


def load_public_dataset(
    url: str,
    timeout: int = 30,
    required_columns: tuple[str, ...] = REQUIRED_PUBLIC_COLUMNS,
) -> pd.DataFrame:
    """Download and validate a public CSV dataset without authentication.

    Args:
        url: Direct unauthenticated ``http://`` or ``https://`` CSV URL.
        timeout: Network timeout in seconds. Defaults to ``30``.
        required_columns: Columns required for KPI and dashboard execution.

    Returns:
        Validated ``pandas.DataFrame``.

    Raises:
        ValueError: If URL scheme is invalid, payload is empty, or required
            columns are missing.
        RuntimeError: If the HTTP download fails or times out.
    """
    cleaned_url = (url or "").strip()
    parsed = urlparse(cleaned_url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError(
            f"Invalid public dataset URL '{url}'. Must start with http:// or https://."
        )

    request = Request(cleaned_url, headers={"User-Agent": "LogisticsDashboard/1.0"})
    try:
        with urlopen(request, timeout=timeout) as response:
            status = getattr(response, "status", 200)
            if status >= 400:
                raise RuntimeError(
                    f"Public dataset download failed with HTTP status {status}."
                )
            payload = response.read()
    except HTTPError as exc:
        raise RuntimeError(
            f"Public dataset download failed with HTTP {exc.code}: {exc.reason}"
        ) from exc
    except (URLError, TimeoutError, OSError) as exc:
        raise RuntimeError(
            f"Unable to download public dataset from host '{parsed.netloc}': {exc}"
        ) from exc

    if not payload or not payload.strip():
        raise ValueError("Downloaded public dataset response is empty.")

    try:
        df = pd.read_csv(io.BytesIO(payload), encoding="utf-8")
    except Exception as exc:
        raise ValueError(f"Downloaded public dataset could not be parsed as UTF-8 CSV: {exc}") from exc

    if "Customer Zipcode" in df.columns:
        df["Customer Zipcode"] = df["Customer Zipcode"].astype("string")

    validate_dataset_columns(df, required_columns=required_columns)
    return df

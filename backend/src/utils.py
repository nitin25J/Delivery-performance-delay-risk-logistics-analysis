"""Shared helper utilities for paths, text normalization, and formatting."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


def get_project_root() -> Path:
    """Return the root directory of the repository."""
    return PROJECT_ROOT


def resolve_project_path(path: str | Path) -> Path:
    """Resolve a path relative to the project root when not already absolute.

    Args:
        path: Absolute or project-relative file/directory path.

    Returns:
        Resolved ``Path`` object.
    """
    candidate = Path(path)
    return candidate if candidate.is_absolute() else PROJECT_ROOT / candidate


def ensure_directory(path: str | Path) -> Path:
    """Create a directory (and missing parents) if it does not already exist.

    Args:
        path: Target directory path.

    Returns:
        Resolved ``Path`` to the ensured directory.
    """
    directory = resolve_project_path(path)
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def to_relative_display_path(path: str | Path) -> str:
    """Format a path relative to the project root using forward slashes."""
    resolved = resolve_project_path(path).resolve()
    try:
        return resolved.relative_to(PROJECT_ROOT.resolve()).as_posix()
    except ValueError:
        return resolved.as_posix()


def normalize_whitespace(series: pd.Series) -> pd.Series:
    """Strip outer whitespace and collapse repeated internal spaces.

    Missing values (``NaN`` / ``NA``) are preserved without conversion to text.

    Args:
        series: Input Pandas Series containing text values.

    Returns:
        Series with normalized single-space formatting.
    """
    mask = series.notna()
    cleaned = series.copy()
    cleaned.loc[mask] = (
        series.loc[mask]
        .astype(str)
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
    )
    return cleaned


def format_zip_code(series: pd.Series, width: int = 5) -> pd.Series:
    """Format numeric or string ZIP codes as zero-padded strings.

    Preserves missing values and strips trailing ``.0`` introduced when ZIP
    codes were initially parsed as floating-point numbers.

    Args:
        series: Input Pandas Series containing ZIP code values.
        width: Target character width for zero-padding. Defaults to ``5``.

    Returns:
        Series of zero-padded ZIP code strings (or ``pd.NA`` for missing).
    """

    def _format_single(value: object) -> object:
        if pd.isna(value):
            return pd.NA
        text = str(value).strip()
        if not text:
            return pd.NA
        try:
            numeric = float(text)
            if numeric.is_integer():
                return str(int(numeric)).zfill(width)
        except ValueError:
            pass
        return text

    return series.map(_format_single).astype("string")

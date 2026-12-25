"""Reusable data profiling, validation, and cleaning pipeline (Phase 2).

Prepares ``dataset/raw/APL_Logistics.csv`` without modifying the raw source file,
inventing missing data, or silently overwriting conflicting business records.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from backend.src.data_loader import (
    DEFAULT_DATA_PATH,
    DEFAULT_PROCESSED_DATA_PATH,
    load_data_with_metadata,
    save_dataframe,
)
from backend.src.utils import (
    ensure_directory,
    format_zip_code,
    normalize_whitespace,
    resolve_project_path,
    to_relative_display_path,
)

DEFAULT_QUALITY_REPORT_PATH = resolve_project_path(
    Path("backend") / "reports" / "phase2" / "data_quality_report.csv"
)
DEFAULT_PROFILE_REPORT_PATH = resolve_project_path(
    Path("backend") / "reports" / "phase2" / "data_profile.txt"
)

KEY_CATEGORICAL_COLUMNS: tuple[str, ...] = (
    "Market",
    "Order Region",
    "Shipping Mode",
    "Customer Segment",
)

EXPECTED_DELIVERY_STATUSES: frozenset[str] = frozenset(
    {"Advance shipping", "Late delivery", "Shipping canceled", "Shipping on time"}
)
CANCELED_ORDER_STATUSES: frozenset[str] = frozenset(
    {"CANCELED", "SUSPECTED_FRAUD"}
)
PAIRED_COLUMNS: tuple[tuple[str, str], ...] = (
    ("Sales per customer", "Order Item Total"),
    ("Benefit per order", "Order Profit Per Order"),
    ("Customer Id", "Order Customer Id"),
    ("Order Item Product Price", "Product Price"),
)


def _text_column_names(df: pd.DataFrame) -> list[str]:
    """Return columns containing string or object values."""
    return df.select_dtypes(include=["object", "string"]).columns.tolist()


def _numeric_column_names(df: pd.DataFrame) -> list[str]:
    """Return numeric (non-boolean) columns."""
    return df.select_dtypes(include=["number"]).columns.tolist()


def profile_dataset(
    df: pd.DataFrame,
    encoding_used: str | None = None,
    source_label: str | None = None,
) -> dict[str, Any]:
    """Generate a structural and statistical profile of a DataFrame.

    Args:
        df: Input DataFrame to profile.
        encoding_used: Optional encoding name used when reading the CSV.
        source_label: Optional display path for the dataset source.

    Returns:
        Dictionary containing dimensions, column metadata, column groups,
        descriptive statistics, and paired-column equivalence checks.
    """
    numeric_cols = _numeric_column_names(df)
    categorical_cols = [col for col in df.columns if col not in numeric_cols]

    column_summary = [
        {
            "column": col,
            "dtype": str(df[col].dtype),
            "non_null": int(df[col].notna().sum()),
            "null_count": int(df[col].isna().sum()),
            "null_pct": round(float(df[col].isna().mean() * 100), 4),
            "nunique": int(df[col].nunique(dropna=True)),
        }
        for col in df.columns
    ]

    numeric_stats = (
        df[numeric_cols].describe().T[["count", "mean", "std", "min", "25%", "50%", "75%", "max"]]
        if numeric_cols
        else pd.DataFrame()
    )

    paired_checks: list[dict[str, Any]] = []
    for col_a, col_b in PAIRED_COLUMNS:
        if col_a in df.columns and col_b in df.columns:
            if pd.api.types.is_numeric_dtype(df[col_a]) and pd.api.types.is_numeric_dtype(df[col_b]):
                mismatch_count = int((df[col_a] - df[col_b]).abs().gt(0.01).sum())
            else:
                mismatch_count = int((df[col_a].astype(str) != df[col_b].astype(str)).sum())
            paired_checks.append(
                {
                    "column_a": col_a,
                    "column_b": col_b,
                    "mismatch_count": mismatch_count,
                }
            )

    return {
        "source": source_label or "in-memory DataFrame",
        "encoding_used": encoding_used or "unspecified",
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "memory_mb": round(float(df.memory_usage(deep=True).sum() / (1024**2)), 2),
        "numeric_columns": numeric_cols,
        "categorical_columns": categorical_cols,
        "column_summary": column_summary,
        "numeric_stats": numeric_stats,
        "paired_checks": paired_checks,
    }


def analyze_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """Compute missing-value counts, percentages, and sample affected indices.

    Args:
        df: Input DataFrame.

    Returns:
        DataFrame with one row per column containing missing-value metrics.
    """
    rows: list[dict[str, Any]] = []
    total_rows = len(df)
    for col in df.columns:
        missing_mask = df[col].isna()
        missing_count = int(missing_mask.sum())
        missing_pct = round((missing_count / total_rows) * 100, 4) if total_rows else 0.0
        sample_indices = df.index[missing_mask][:10].tolist()
        rows.append(
            {
                "column": col,
                "missing_count": missing_count,
                "missing_pct": missing_pct,
                "sample_row_indices": sample_indices,
            }
        )
    return (
        pd.DataFrame(rows)
        .sort_values(["missing_count", "column"], ascending=[False, True])
        .reset_index(drop=True)
    )


def detect_duplicates(df: pd.DataFrame) -> dict[str, Any]:
    """Identify exact duplicate rows across all columns.

    Args:
        df: Input DataFrame.

    Returns:
        Dictionary containing duplicate count, total rows involved, and sample
        row indices.
    """
    dup_mask = df.duplicated(keep="first")
    dup_all_mask = df.duplicated(keep=False)
    return {
        "exact_duplicate_rows": int(dup_mask.sum()),
        "rows_in_duplicate_groups": int(dup_all_mask.sum()),
        "duplicate_pct": round(float(dup_mask.mean() * 100), 4) if len(df) else 0.0,
        "sample_indices": df.index[dup_mask][:10].tolist(),
    }


def inspect_categorical_columns(
    df: pd.DataFrame,
    columns: tuple[str, ...] | None = None,
) -> dict[str, dict[str, Any]]:
    """Inspect unique values and whitespace issues in categorical columns.

    Args:
        df: Input DataFrame.
        columns: Optional subset of columns to inspect. Defaults to
            ``KEY_CATEGORICAL_COLUMNS`` plus remaining text columns present.

    Returns:
        Mapping from column name to inspection metadata.
    """
    target_cols = (
        [col for col in columns if col in df.columns]
        if columns is not None
        else list(
            dict.fromkeys(
                [col for col in KEY_CATEGORICAL_COLUMNS if col in df.columns]
                + _text_column_names(df)
            )
        )
    )

    inspection: dict[str, dict[str, Any]] = {}
    for col in target_cols:
        non_null = df[col].dropna().astype(str)
        lead_trail = int((non_null != non_null.str.strip()).sum())
        repeated_spaces = int(non_null.str.contains(r"\s{2,}", regex=True).sum())
        unique_values = sorted(non_null.unique().tolist())
        inspection[col] = {
            "unique_count": len(unique_values),
            "leading_trailing_whitespace_rows": lead_trail,
            "repeated_internal_whitespace_rows": repeated_spaces,
            "sample_values": unique_values if len(unique_values) <= 30 else unique_values[:15],
        }
    return inspection


def validate_dataset(df: pd.DataFrame) -> list[dict[str, Any]]:
    """Run domain and integrity validation checks on core dataset columns.

    Checks shipping durations, ``Late_delivery_risk``, coordinate ranges and
    hemisphere consistency, sales/profit/discount/quantity/pricing rules,
    ``Customer State`` patterns, and ``Category Id`` to ``Category Name``
    mapping consistency.

    Args:
        df: DataFrame to validate.

    Returns:
        List of structured check result dictionaries.
    """
    results: list[dict[str, Any]] = []

    def _add(check: str, invalid_count: int, status: str, details: str) -> None:
        results.append(
            {
                "check": check,
                "invalid_count": int(invalid_count),
                "status": status,
                "details": details,
            }
        )

    if "Days for shipping (real)" in df.columns:
        real_days = df["Days for shipping (real)"]
        neg = int((real_days < 0).sum())
        zero = int((real_days == 0).sum())
        _add(
            "Days for shipping (real) < 0",
            neg,
            "PASS" if neg == 0 else "WARNING",
            "Negative actual shipping days should not occur.",
        )
        zero_non_same_day = 0
        if "Shipping Mode" in df.columns:
            zero_non_same_day = int(
                ((real_days == 0) & (df["Shipping Mode"] != "Same Day")).sum()
            )
        _add(
            "Days for shipping (real) == 0 (non-Same Day)",
            zero_non_same_day,
            "PASS" if zero_non_same_day == 0 else "WARNING",
            f"Total zero-day real shipments: {zero} (all Same Day expected).",
        )

    if "Days for shipment (scheduled)" in df.columns:
        sched_days = df["Days for shipment (scheduled)"]
        neg = int((sched_days < 0).sum())
        zero = int((sched_days == 0).sum())
        _add(
            "Days for shipment (scheduled) < 0",
            neg,
            "PASS" if neg == 0 else "WARNING",
            "Negative scheduled shipping days should not occur.",
        )
        zero_non_same_day = 0
        if "Shipping Mode" in df.columns:
            zero_non_same_day = int(
                ((sched_days == 0) & (df["Shipping Mode"] != "Same Day")).sum()
            )
        _add(
            "Days for shipment (scheduled) == 0 (non-Same Day)",
            zero_non_same_day,
            "PASS" if zero_non_same_day == 0 else "WARNING",
            f"Total zero-day scheduled shipments: {zero} (all Same Day expected).",
        )

    if "Late_delivery_risk" in df.columns:
        invalid_risk = int((~df["Late_delivery_risk"].isin([0, 1])).sum())
        _add(
            "Late_delivery_risk binary {0, 1}",
            invalid_risk,
            "PASS" if invalid_risk == 0 else "FAIL",
            "Valid values are strictly 0 (not flagged) and 1 (late risk).",
        )

    if "Delivery Status" in df.columns:
        unexpected_status = int(
            (~df["Delivery Status"].isin(EXPECTED_DELIVERY_STATUSES)).sum()
        )
        _add(
            "Delivery Status expected categories",
            unexpected_status,
            "PASS" if unexpected_status == 0 else "WARNING",
            f"Expected: {sorted(EXPECTED_DELIVERY_STATUSES)}.",
        )

    if {"Latitude", "Longitude"}.issubset(df.columns):
        bad_lat = int(((df["Latitude"] < -90) | (df["Latitude"] > 90)).sum())
        bad_lon = int(((df["Longitude"] < -180) | (df["Longitude"] > 180)).sum())
        _add(
            "Latitude within [-90, 90]",
            bad_lat,
            "PASS" if bad_lat == 0 else "FAIL",
            "Global latitude range check.",
        )
        _add(
            "Longitude within [-180, 180]",
            bad_lon,
            "PASS" if bad_lon == 0 else "FAIL",
            "Global longitude range check.",
        )

        if "Customer Country" in df.columns:
            us_pr_mask = df["Customer Country"].isin(["EE. UU.", "Puerto Rico"])
            neg_lat_us = int((us_pr_mask & (df["Latitude"] < 0)).sum())
            pos_lon_us = int((us_pr_mask & (df["Longitude"] > 0)).sum())
            _add(
                "US/PR rows with Latitude < 0 (geocoding anomaly)",
                neg_lat_us,
                "PASS" if neg_lat_us == 0 else "UNRESOLVED",
                "Retained without fabrication; likely source geocoding error.",
            )
            _add(
                "US/PR rows with Longitude > 0 (geocoding anomaly)",
                pos_lon_us,
                "PASS" if pos_lon_us == 0 else "UNRESOLVED",
                "Retained without fabrication; likely missing minus sign or wrong geocode.",
            )

    if "Sales" in df.columns:
        bad_sales = int((df["Sales"] <= 0).sum())
        _add("Sales <= 0", bad_sales, "PASS" if bad_sales == 0 else "WARNING", "Gross sales should be positive.")

    if "Sales per customer" in df.columns:
        bad_spc = int((df["Sales per customer"] <= 0).sum())
        _add(
            "Sales per customer <= 0",
            bad_spc,
            "PASS" if bad_spc == 0 else "WARNING",
            "Net sales per customer should be positive.",
        )

    if "Order Item Quantity" in df.columns:
        bad_qty = int((df["Order Item Quantity"] <= 0).sum())
        _add(
            "Order Item Quantity <= 0",
            bad_qty,
            "PASS" if bad_qty == 0 else "FAIL",
            "Item quantity must be strictly positive.",
        )

    for price_col in ("Product Price", "Order Item Product Price"):
        if price_col in df.columns:
            bad_price = int((df[price_col] <= 0).sum())
            _add(
                f"{price_col} <= 0",
                bad_price,
                "PASS" if bad_price == 0 else "FAIL",
                "Unit product price must be strictly positive.",
            )

    if {"Order Item Discount", "Sales"}.issubset(df.columns):
        neg_disc = int((df["Order Item Discount"] < 0).sum())
        over_disc = int((df["Order Item Discount"] > df["Sales"]).sum())
        _add(
            "Order Item Discount < 0",
            neg_disc,
            "PASS" if neg_disc == 0 else "FAIL",
            "Discounts should be non-negative.",
        )
        _add(
            "Order Item Discount > Sales",
            over_disc,
            "PASS" if over_disc == 0 else "FAIL",
            "Discounts should not exceed gross sales.",
        )

    if "Order Item Discount Rate" in df.columns:
        bad_rate = int(
            ((df["Order Item Discount Rate"] < 0) | (df["Order Item Discount Rate"] > 1)).sum()
        )
        _add(
            "Order Item Discount Rate outside [0, 1]",
            bad_rate,
            "PASS" if bad_rate == 0 else "FAIL",
            "Discount rate must lie between 0 and 1.",
        )

    if {"Order Item Discount", "Sales", "Order Item Discount Rate"}.issubset(df.columns):
        disc_diff = (
            df["Order Item Discount"] - df["Sales"] * df["Order Item Discount Rate"]
        ).abs()
        disc_mismatch = int(disc_diff.gt(0.05).sum())
        _add(
            "Discount vs Sales * Discount Rate (diff > 0.05)",
            disc_mismatch,
            "PASS" if disc_mismatch == 0 else "INFO",
            "Rounding of discount rate (e.g., 0.055 stored as 0.06) causes minor differences.",
        )

    if {"Sales", "Order Item Product Price", "Order Item Quantity"}.issubset(df.columns):
        sales_calc_diff = (
            df["Sales"] - df["Order Item Product Price"] * df["Order Item Quantity"]
        ).abs()
        _add(
            "Sales vs Product Price * Quantity (diff > 0.05)",
            int(sales_calc_diff.gt(0.05).sum()),
            "PASS" if int(sales_calc_diff.gt(0.05).sum()) == 0 else "WARNING",
            "Arithmetic consistency check for gross item sales.",
        )

    if {"Order Item Total", "Sales", "Order Item Discount"}.issubset(df.columns):
        total_diff = (
            df["Order Item Total"] - (df["Sales"] - df["Order Item Discount"])
        ).abs()
        _add(
            "Order Item Total vs Sales - Discount (diff > 0.05)",
            int(total_diff.gt(0.05).sum()),
            "PASS" if int(total_diff.gt(0.05).sum()) == 0 else "WARNING",
            "Arithmetic consistency check for net item total.",
        )

    if "Benefit per order" in df.columns:
        neg_profit = int((df["Benefit per order"] < 0).sum())
        _add(
            "Benefit per order < 0 (loss-making orders)",
            neg_profit,
            "INFO" if neg_profit > 0 else "PASS",
            "Negative profit records are retained; not deleted as invalid data.",
        )

    if "Order Item Profit Ratio" in df.columns:
        neg_ratio = int((df["Order Item Profit Ratio"] < 0).sum())
        _add(
            "Order Item Profit Ratio < 0",
            neg_ratio,
            "INFO" if neg_ratio > 0 else "PASS",
            "Consistent with negative Benefit per order records.",
        )

    if {"Order Item Profit Ratio", "Benefit per order", "Sales per customer"}.issubset(df.columns):
        valid_denom = df["Sales per customer"] != 0
        ratio_diff = (
            df.loc[valid_denom, "Order Item Profit Ratio"]
            - df.loc[valid_denom, "Benefit per order"]
            / df.loc[valid_denom, "Sales per customer"]
        ).abs()
        ratio_mismatch = int(ratio_diff.gt(0.01).sum())
        _add(
            "Profit Ratio vs Benefit / Sales per customer (diff > 0.01)",
            ratio_mismatch,
            "PASS" if ratio_mismatch == 0 else "WARNING",
            "Arithmetic consistency check for profit ratio.",
        )

    if "Customer State" in df.columns:
        bad_state = int(
            (~df["Customer State"].dropna().astype(str).str.match(r"^[A-Za-z]{2}$")).sum()
        )
        _add(
            "Customer State non-2-letter code",
            bad_state,
            "PASS" if bad_state == 0 else "WARNING",
            "Detects numeric ZIP codes or malformed values inside Customer State.",
        )

    if {"Category Id", "Category Name"}.issubset(df.columns):
        pairs = df[["Category Id", "Category Name"]].drop_duplicates()
        dup_names = pairs[pairs.duplicated("Category Name", keep=False)]
        _add(
            "Category Name mapped to multiple Category Ids",
            int(len(dup_names)),
            "PASS" if dup_names.empty else "UNRESOLVED",
            (
                "Duplicate mapping preserved: "
                + ", ".join(
                    f"{row['Category Name']} (ID {row['Category Id']})"
                    for _, row in dup_names.sort_values(["Category Name", "Category Id"]).iterrows()
                )
                if not dup_names.empty
                else "One-to-one mapping."
            ),
        )

    return results


def validate_delivery_data(df: pd.DataFrame) -> dict[str, Any]:
    """Examine shipping duration differences, delivery statuses, and conflicts.

    Does not modify ``df`` or overwrite conflicting flags.

    Args:
        df: Input DataFrame containing delivery columns.

    Returns:
        Dictionary summarizing duration differences, cross-tabulations,
        canceled shipments, and status-versus-risk discrepancies.
    """
    required = {
        "Days for shipping (real)",
        "Days for shipment (scheduled)",
        "Delivery Status",
        "Late_delivery_risk",
    }
    missing = required - set(df.columns)
    if missing:
        raise KeyError(f"Missing required delivery columns: {sorted(missing)}")

    diff = df["Days for shipping (real)"] - df["Days for shipment (scheduled)"]
    is_canceled = df["Delivery Status"] == "Shipping canceled"
    canceled_late_duration = is_canceled & (diff > 0) & (df["Late_delivery_risk"] == 0)

    non_canceled = ~is_canceled
    non_canceled_conflicts = int(
        (non_canceled & ((diff > 0) != (df["Late_delivery_risk"] == 1))).sum()
    )

    status_vs_risk = pd.crosstab(df["Delivery Status"], df["Late_delivery_risk"], margins=True)
    status_vs_order = (
        pd.crosstab(df["Delivery Status"], df["Order Status"], margins=True)
        if "Order Status" in df.columns
        else pd.DataFrame()
    )

    return {
        "duration_diff_distribution": {
            int(k): int(v) for k, v in diff.value_counts().sort_index().items()
        },
        "early_deliveries_count": int((diff < 0).sum()),
        "on_time_duration_count": int((diff == 0).sum()),
        "late_duration_count": int((diff > 0).sum()),
        "canceled_shipments_count": int(is_canceled.sum()),
        "canceled_with_real_gt_scheduled_and_risk_0": int(canceled_late_duration.sum()),
        "non_canceled_duration_vs_risk_conflicts": non_canceled_conflicts,
        "status_vs_risk_table": status_vs_risk,
        "status_vs_order_table": status_vs_order,
    }


def standardize_text_columns(
    df: pd.DataFrame,
    columns: list[str] | None = None,
) -> tuple[pd.DataFrame, dict[str, int]]:
    """Normalize unnecessary whitespace across text columns without altering meaning.

    Args:
        df: Input DataFrame.
        columns: Optional subset of columns. Defaults to all text columns.

    Returns:
        Tuple of ``(updated_df, changed_row_counts_by_column)``.
    """
    cleaned = df.copy()
    target_cols = columns if columns is not None else _text_column_names(cleaned)
    changed_counts: dict[str, int] = {}

    for col in target_cols:
        if col not in cleaned.columns:
            continue
        before = cleaned[col]
        after = normalize_whitespace(before)
        changed = int(((before != after) & before.notna()).sum())
        if changed > 0:
            cleaned[col] = after
            changed_counts[col] = changed

    return cleaned, changed_counts


def handle_missing_and_shifted_records(
    df: pd.DataFrame,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Handle missing customer fields and demonstrably shifted address rows.

    Strategy:
    - If ``Customer Zipcode`` is null, ``Customer State`` is a 5-digit ZIP,
      ``Customer City`` is a 2-letter state code, and ``Customer Street`` is
      non-null, shift those three verified fields back into their proper
      columns and set missing ``Customer Street`` to ``"Unknown"`` without
      inventing street names.
    - Fill remaining missing ``Customer Lname`` values with ``"Unknown"`` to
      preserve all customer records without fabricating names.
    - Format ``Customer Zipcode`` as a zero-padded 5-character string so
      leading zeros (e.g., Puerto Rico ZIP codes) are retained.

    Args:
        df: Input DataFrame.

    Returns:
        Tuple of ``(updated_df, handling_summary)``.
    """
    cleaned = df.copy()
    summary: dict[str, Any] = {
        "shifted_address_rows_repaired": 0,
        "shifted_address_indices": [],
        "missing_lname_filled_unknown": 0,
        "remaining_missing_zipcode": 0,
        "zipcode_zero_padded": False,
    }

    address_cols = {"Customer Street", "Customer City", "Customer State", "Customer Zipcode"}
    if address_cols.issubset(cleaned.columns):
        state_str = cleaned["Customer State"].astype(str).str.strip()
        city_str = cleaned["Customer City"].astype(str).str.strip()
        shifted_mask = (
            cleaned["Customer Zipcode"].isna()
            & state_str.str.match(r"^\d{5}$")
            & city_str.str.match(r"^[A-Za-z]{2}$")
            & cleaned["Customer Street"].notna()
        )
        shifted_indices = cleaned.index[shifted_mask].tolist()
        if shifted_indices:
            repaired_city = cleaned.loc[shifted_mask, "Customer Street"].copy()
            repaired_state = cleaned.loc[shifted_mask, "Customer City"].copy()
            repaired_zip = cleaned.loc[shifted_mask, "Customer State"].copy()

            cleaned.loc[shifted_mask, "Customer Zipcode"] = repaired_zip.astype(float)
            cleaned.loc[shifted_mask, "Customer State"] = repaired_state
            cleaned.loc[shifted_mask, "Customer City"] = repaired_city
            cleaned.loc[shifted_mask, "Customer Street"] = "Unknown"

            summary["shifted_address_rows_repaired"] = len(shifted_indices)
            summary["shifted_address_indices"] = shifted_indices

        cleaned["customer_address_repaired"] = shifted_mask
        cleaned["Customer Zipcode"] = format_zip_code(cleaned["Customer Zipcode"], width=5)
        summary["zipcode_zero_padded"] = True
        summary["remaining_missing_zipcode"] = int(cleaned["Customer Zipcode"].isna().sum())

    if "Customer Lname" in cleaned.columns:
        missing_lname_mask = cleaned["Customer Lname"].isna()
        missing_count = int(missing_lname_mask.sum())
        cleaned["missing_customer_lname"] = missing_lname_mask
        if missing_count > 0:
            cleaned["Customer Lname"] = cleaned["Customer Lname"].fillna("Unknown")
        summary["missing_lname_filled_unknown"] = missing_count

    return cleaned, summary


def add_delivery_validation_flags(df: pd.DataFrame) -> pd.DataFrame:
    """Add transparent delivery validation flags without overwriting raw fields.

    Adds:
    - ``shipping_days_diff``: ``Days for shipping (real) - Days for shipment (scheduled)``.
    - ``is_canceled_shipment``: ``True`` when ``Delivery Status == "Shipping canceled"``.
    - ``canceled_late_duration_flag``: ``True`` for canceled shipments where
      actual days exceed scheduled days while ``Late_delivery_risk`` remains ``0``.

    Args:
        df: Input DataFrame.

    Returns:
        Copy of ``df`` with validation flag columns appended.
    """
    cleaned = df.copy()
    if {"Days for shipping (real)", "Days for shipment (scheduled)"}.issubset(cleaned.columns):
        cleaned["shipping_days_diff"] = (
            cleaned["Days for shipping (real)"] - cleaned["Days for shipment (scheduled)"]
        )

    if "Delivery Status" in cleaned.columns:
        cleaned["is_canceled_shipment"] = cleaned["Delivery Status"] == "Shipping canceled"
        if {"shipping_days_diff", "Late_delivery_risk"}.issubset(cleaned.columns):
            cleaned["canceled_late_duration_flag"] = (
                cleaned["is_canceled_shipment"]
                & (cleaned["shipping_days_diff"] > 0)
                & (cleaned["Late_delivery_risk"] == 0)
            )
    return cleaned


def clean_logistics_data(
    df: pd.DataFrame,
    remove_exact_duplicates: bool = True,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Run the reproducible Phase 2 cleaning pipeline on a raw DataFrame.

    Args:
        df: Raw logistics DataFrame.
        remove_exact_duplicates: Drop exact full-row duplicates when present.

    Returns:
        Tuple of ``(cleaned_df, cleaning_summary)``.
    """
    original_rows, original_cols = df.shape
    cleaned = df.copy()

    # 1. Exact duplicate removal (only when present)
    dup_info = detect_duplicates(cleaned)
    duplicates_removed = 0
    if remove_exact_duplicates and dup_info["exact_duplicate_rows"] > 0:
        before_rows = len(cleaned)
        cleaned = cleaned.drop_duplicates(keep="first").reset_index(drop=True)
        duplicates_removed = before_rows - len(cleaned)

    # 2. Missing value and shifted customer-address handling
    cleaned, missing_handling = handle_missing_and_shifted_records(cleaned)

    # 3. Whitespace normalization across text columns
    cleaned, whitespace_changes = standardize_text_columns(cleaned)

    # 4. Delivery validation flags (non-destructive)
    cleaned = add_delivery_validation_flags(cleaned)

    final_rows, final_cols = cleaned.shape
    summary = {
        "original_rows": int(original_rows),
        "original_columns": int(original_cols),
        "final_rows": int(final_rows),
        "final_columns": int(final_cols),
        "rows_removed": int(original_rows - final_rows),
        "duplicates_detected": dup_info["exact_duplicate_rows"],
        "duplicates_removed": int(duplicates_removed),
        "missing_handling": missing_handling,
        "whitespace_changes": whitespace_changes,
        "added_columns": [
            col for col in cleaned.columns if col not in df.columns
        ],
    }
    return cleaned, summary


def build_quality_report(
    raw_profile: dict[str, Any],
    cleaned_df: pd.DataFrame,
    cleaning_summary: dict[str, Any],
    missing_df: pd.DataFrame,
    dup_info: dict[str, Any],
    validation_results: list[dict[str, Any]],
    delivery_validation: dict[str, Any],
    cleaned_validation_results: list[dict[str, Any]] | None = None,
) -> pd.DataFrame:
    """Compile a structured CSV-ready data quality report.

    Returns:
        DataFrame with columns:
        ``section``, ``metric_or_column``, ``value``, ``status``, ``details``.
    """
    records: list[dict[str, Any]] = []

    def _row(section: str, metric: str, value: Any, status: str, details: str) -> None:
        records.append(
            {
                "section": section,
                "metric_or_column": metric,
                "value": value,
                "status": status,
                "details": details,
            }
        )

    # Overview
    _row("Overview", "Original row count", cleaning_summary["original_rows"], "INFO", f"Source: {raw_profile['source']}")
    _row("Overview", "Original column count", cleaning_summary["original_columns"], "INFO", f"Encoding used: {raw_profile['encoding_used']}")
    _row("Overview", "Final row count", cleaning_summary["final_rows"], "INFO", f"Rows removed: {cleaning_summary['rows_removed']}")
    _row("Overview", "Final column count", cleaning_summary["final_columns"], "INFO", f"Added helper flag columns: {cleaning_summary['added_columns']}")

    # Missing values (raw)
    missing_only = missing_df[missing_df["missing_count"] > 0]
    if missing_only.empty:
        _row("Missing Values", "All columns", 0, "PASS", "No missing values in raw dataset.")
    else:
        for _, item in missing_only.iterrows():
            _row(
                "Missing Values",
                item["column"],
                f"{item['missing_count']} ({item['missing_pct']}%)",
                "HANDLED",
                f"Sample raw row indices: {item['sample_row_indices']}",
            )

    # Duplicates
    _row(
        "Duplicates",
        "Exact duplicate rows",
        dup_info["exact_duplicate_rows"],
        "PASS" if dup_info["exact_duplicate_rows"] == 0 else "HANDLED",
        f"Duplicates removed: {cleaning_summary['duplicates_removed']}",
    )

    # Validation checks (raw)
    for check in validation_results:
        _row("Validation (Raw)", check["check"], check["invalid_count"], check["status"], check["details"])

    # Delivery validation
    _row("Delivery Validation", "Early shipments (real < scheduled)", delivery_validation["early_deliveries_count"], "INFO", "Corresponds to Advance shipping and early canceled rows.")
    _row("Delivery Validation", "On-time duration (real == scheduled)", delivery_validation["on_time_duration_count"], "INFO", "Corresponds to Shipping on time and on-time canceled rows.")
    _row("Delivery Validation", "Late duration (real > scheduled)", delivery_validation["late_duration_count"], "INFO", "Includes Late delivery plus canceled rows where real > scheduled.")
    _row("Delivery Validation", "Canceled shipments (Delivery Status = Shipping canceled)", delivery_validation["canceled_shipments_count"], "FLAGGED", "Retained and flagged via is_canceled_shipment.")
    _row(
        "Delivery Validation",
        "Canceled rows with real > scheduled and Late_delivery_risk == 0",
        delivery_validation["canceled_with_real_gt_scheduled_and_risk_0"],
        "UNRESOLVED",
        "Raw Late_delivery_risk not overwritten; flagged via canceled_late_duration_flag.",
    )
    _row(
        "Delivery Validation",
        "Non-canceled duration vs Late_delivery_risk conflicts",
        delivery_validation["non_canceled_duration_vs_risk_conflicts"],
        "PASS" if delivery_validation["non_canceled_duration_vs_risk_conflicts"] == 0 else "FAIL",
        "Verifies consistency across non-canceled shipments.",
    )

    # Cleaning actions
    mh = cleaning_summary["missing_handling"]
    _row(
        "Cleaning Actions",
        "Shifted customer address rows repaired",
        mh["shifted_address_rows_repaired"],
        "APPLIED",
        f"Raw indices: {mh['shifted_address_indices']}; shifted City/State/Zip back and set Street='Unknown'.",
    )
    _row(
        "Cleaning Actions",
        "Missing Customer Lname filled with 'Unknown'",
        mh["missing_lname_filled_unknown"],
        "APPLIED",
        "Customer records preserved; no names invented.",
    )
    _row(
        "Cleaning Actions",
        "Customer Zipcode zero-padded to 5 characters",
        mh["zipcode_zero_padded"],
        "APPLIED",
        f"Remaining missing Customer Zipcode values: {mh['remaining_missing_zipcode']}.",
    )
    for col, count in cleaning_summary["whitespace_changes"].items():
        _row(
            "Cleaning Actions",
            f"Whitespace normalized: {col}",
            count,
            "APPLIED",
            "Trimmed leading/trailing spaces and collapsed repeated internal spaces.",
        )

    # Post-cleaning validation snapshot
    if cleaned_validation_results is not None:
        remaining_nulls = int(cleaned_df.isna().sum().sum())
        _row("Post-Cleaning Check", "Total remaining missing cells", remaining_nulls, "PASS" if remaining_nulls == 0 else "WARNING", "Across all columns in cleaned_logistics.csv.")
        for check in cleaned_validation_results:
            if check["check"] in {"Customer State non-2-letter code", "Late_delivery_risk binary {0, 1}"}:
                _row("Post-Cleaning Check", check["check"], check["invalid_count"], check["status"], check["details"])

    return pd.DataFrame(records)


def format_data_profile(
    profile: dict[str, Any],
    missing_df: pd.DataFrame,
    dup_info: dict[str, Any],
    categorical_info: dict[str, dict[str, Any]],
    delivery_validation: dict[str, Any],
    validation_results: list[dict[str, Any]],
    cleaning_summary: dict[str, Any],
) -> str:
    """Format a readable plain-text data profile report."""
    lines: list[str] = [
        "=" * 78,
        "PHASE 2 DATA PROFILE REPORT",
        "Project: Delivery Performance, Delay Risk, and Logistics Efficiency Analysis",
        "Developer: Nitin",
        "=" * 78,
        "",
        "1. DATASET OVERVIEW",
        f"   Source:           {profile['source']}",
        f"   Encoding Used:    {profile['encoding_used']}",
        f"   Original Shape:   {profile['rows']} rows x {profile['columns']} columns",
        f"   Cleaned Shape:    {cleaning_summary['final_rows']} rows x {cleaning_summary['final_columns']} columns",
        f"   Memory (raw):     {profile['memory_mb']} MB",
        f"   Numeric Columns:  {len(profile['numeric_columns'])}",
        f"   Other Columns:    {len(profile['categorical_columns'])}",
        "",
        "2. COLUMN TYPES & COMPLETENESS (RAW)",
        f"   {'Column':<32} {'Dtype':<10} {'Non-Null':>10} {'Nulls':>8} {'Null%':>8} {'Unique':>8}",
        "   " + "-" * 80,
    ]
    for item in profile["column_summary"]:
        lines.append(
            f"   {item['column']:<32} {item['dtype']:<10} {item['non_null']:>10} "
            f"{item['null_count']:>8} {item['null_pct']:>7.4f}% {item['nunique']:>8}"
        )

    lines.extend(["", "3. NUMERIC DESCRIPTIVE STATISTICS (RAW)"])
    if not profile["numeric_stats"].empty:
        lines.append(profile["numeric_stats"].to_string())

    lines.extend(["", "4. MISSING VALUE SUMMARY (RAW)"])
    missing_only = missing_df[missing_df["missing_count"] > 0]
    if missing_only.empty:
        lines.append("   No missing values detected.")
    else:
        for _, row in missing_only.iterrows():
            lines.append(
                f"   - {row['column']}: {row['missing_count']} missing ({row['missing_pct']}%) "
                f"| sample indices: {row['sample_row_indices']}"
            )

    lines.extend(
        [
            "",
            "5. DUPLICATE DETECTION (RAW)",
            f"   Exact duplicate rows:     {dup_info['exact_duplicate_rows']} ({dup_info['duplicate_pct']}%)",
            f"   Rows in duplicate groups: {dup_info['rows_in_duplicate_groups']}",
            "",
            "6. PAIRED COLUMN EQUIVALENCE CHECKS",
        ]
    )
    for pair in profile["paired_checks"]:
        lines.append(
            f"   - {pair['column_a']} vs {pair['column_b']}: "
            f"{pair['mismatch_count']} mismatches"
        )

    lines.extend(["", "7. CATEGORICAL INSPECTION (RAW)"])
    for col in KEY_CATEGORICAL_COLUMNS:
        if col in categorical_info:
            info = categorical_info[col]
            lines.append(
                f"   - {col} ({info['unique_count']} unique | "
                f"outer ws rows: {info['leading_trailing_whitespace_rows']}, "
                f"repeated ws rows: {info['repeated_internal_whitespace_rows']})"
            )
            lines.append(f"     Values: {info['sample_values']}")

    ws_other = {
        col: info
        for col, info in categorical_info.items()
        if col not in KEY_CATEGORICAL_COLUMNS
        and (
            info["leading_trailing_whitespace_rows"] > 0
            or info["repeated_internal_whitespace_rows"] > 0
        )
    }
    if ws_other:
        lines.append("   Other text columns with whitespace issues:")
        for col, info in ws_other.items():
            lines.append(
                f"   - {col}: outer ws rows={info['leading_trailing_whitespace_rows']}, "
                f"repeated ws rows={info['repeated_internal_whitespace_rows']}"
            )

    lines.extend(
        [
            "",
            "8. DELIVERY VALIDATION (RAW)",
            f"   Duration diff (real - scheduled) counts: {delivery_validation['duration_diff_distribution']}",
            f"   Early (diff < 0):                        {delivery_validation['early_deliveries_count']}",
            f"   On time (diff == 0):                     {delivery_validation['on_time_duration_count']}",
            f"   Late duration (diff > 0):                {delivery_validation['late_duration_count']}",
            f"   Canceled shipments:                      {delivery_validation['canceled_shipments_count']}",
            f"   Canceled with diff > 0 & risk == 0:      {delivery_validation['canceled_with_real_gt_scheduled_and_risk_0']}",
            f"   Non-canceled duration/risk conflicts:    {delivery_validation['non_canceled_duration_vs_risk_conflicts']}",
            "",
            "   Crosstab: Delivery Status vs Late_delivery_risk",
            delivery_validation["status_vs_risk_table"].to_string(),
        ]
    )
    if not delivery_validation["status_vs_order_table"].empty:
        lines.extend(
            [
                "",
                "   Crosstab: Delivery Status vs Order Status",
                delivery_validation["status_vs_order_table"].to_string(),
            ]
        )

    lines.extend(["", "9. DATA VALIDATION CHECKS (RAW)"])
    for item in validation_results:
        lines.append(
            f"   [{item['status']:<10}] {item['check']}: {item['invalid_count']} | {item['details']}"
        )

    mh = cleaning_summary["missing_handling"]
    lines.extend(
        [
            "",
            "10. CLEANING ACTIONS APPLIED",
            f"   - Duplicates removed:              {cleaning_summary['duplicates_removed']}",
            f"   - Shifted address rows repaired:   {mh['shifted_address_rows_repaired']} (indices: {mh['shifted_address_indices']})",
            f"   - Missing Customer Lname filled:   {mh['missing_lname_filled_unknown']} (set to 'Unknown')",
            f"   - Customer Zipcode zero-padded:    {mh['zipcode_zero_padded']} (width=5; reload with dtype={{'Customer Zipcode': str}} to keep leading zeros)",
            f"   - Whitespace normalized columns:   {cleaning_summary['whitespace_changes']}",
            f"   - Added helper flag columns:       {cleaning_summary['added_columns']}",
            "",
            "11. NOTES & UNRESOLVED SOURCE-DATA ISSUES",
            "   - Original raw CSV (dataset/raw/APL_Logistics.csv) was not modified.",
            "   - Shifted address rows (3) had missing Street values; set to 'Unknown' without inventing addresses.",
            "   - Missing Customer Lname values (8) have no matching Customer Id rows elsewhere; set to 'Unknown'.",
            "   - US/PR geocoding anomalies (Longitude > 0 or Latitude < 0) are retained unmodified.",
            "   - Canceled shipments (7,754) and those with real > scheduled & Late_delivery_risk == 0 (4,423) are preserved and flagged.",
            "   - Duplicate Category Name mapping ('Electronics' mapped to IDs 13 and 37) is preserved.",
            "   - 'EE. UU.' in Customer Country is preserved as the original business label for United States.",
            "   - Paired redundant columns are retained intact for transparency and downstream compatibility.",
            "",
        ]
    )
    return "\n".join(lines)


def run_phase2_pipeline(
    input_path: str | Path | None = None,
    processed_path: str | Path | None = None,
    quality_report_path: str | Path | None = None,
    profile_report_path: str | Path | None = None,
) -> dict[str, Any]:
    """Execute the full Phase 2 profiling, validation, and cleaning pipeline.

    Args:
        input_path: Optional raw CSV path. Defaults to ``dataset/raw/APL_Logistics.csv``.
        processed_path: Optional cleaned CSV output path.
        quality_report_path: Optional CSV data quality report path.
        profile_report_path: Optional text data profile report path.

    Returns:
        Dictionary containing paths, summary metrics, and generated report frames.
    """
    source_path = resolve_project_path(input_path) if input_path is not None else DEFAULT_DATA_PATH
    out_processed = (
        resolve_project_path(processed_path)
        if processed_path is not None
        else DEFAULT_PROCESSED_DATA_PATH
    )
    out_quality = (
        resolve_project_path(quality_report_path)
        if quality_report_path is not None
        else DEFAULT_QUALITY_REPORT_PATH
    )
    out_profile = (
        resolve_project_path(profile_report_path)
        if profile_report_path is not None
        else DEFAULT_PROFILE_REPORT_PATH
    )

    raw_df, encoding_used = load_data_with_metadata(source_path)
    source_label = to_relative_display_path(source_path)

    raw_profile = profile_dataset(raw_df, encoding_used=encoding_used, source_label=source_label)
    missing_df = analyze_missing_values(raw_df)
    dup_info = detect_duplicates(raw_df)
    categorical_info = inspect_categorical_columns(raw_df)
    validation_results = validate_dataset(raw_df)
    delivery_validation = validate_delivery_data(raw_df)

    cleaned_df, cleaning_summary = clean_logistics_data(raw_df)
    cleaned_validation_results = validate_dataset(cleaned_df)

    quality_report_df = build_quality_report(
        raw_profile=raw_profile,
        cleaned_df=cleaned_df,
        cleaning_summary=cleaning_summary,
        missing_df=missing_df,
        dup_info=dup_info,
        validation_results=validation_results,
        delivery_validation=delivery_validation,
        cleaned_validation_results=cleaned_validation_results,
    )
    profile_text = format_data_profile(
        profile=raw_profile,
        missing_df=missing_df,
        dup_info=dup_info,
        categorical_info=categorical_info,
        delivery_validation=delivery_validation,
        validation_results=validation_results,
        cleaning_summary=cleaning_summary,
    )

    save_dataframe(cleaned_df, out_processed, index=False, encoding="utf-8")
    save_dataframe(quality_report_df, out_quality, index=False, encoding="utf-8")
    ensure_directory(out_profile.parent)
    out_profile.write_text(profile_text, encoding="utf-8")

    return {
        "encoding_used": encoding_used,
        "processed_path": to_relative_display_path(out_processed),
        "quality_report_path": to_relative_display_path(out_quality),
        "profile_report_path": to_relative_display_path(out_profile),
        "cleaning_summary": cleaning_summary,
        "missing_df": missing_df,
        "dup_info": dup_info,
        "delivery_validation": delivery_validation,
        "validation_results": validation_results,
        "quality_report_df": quality_report_df,
    }


def main() -> None:
    """CLI entry point for running the Phase 2 data preparation pipeline."""
    result = run_phase2_pipeline()
    summary = result["cleaning_summary"]
    print("Phase 2 data preparation pipeline completed.")
    print(f"Encoding used: {result['encoding_used']}")
    print(
        f"Dimensions: {summary['original_rows']}x{summary['original_columns']} "
        f"-> {summary['final_rows']}x{summary['final_columns']}"
    )
    print(f"Exact duplicates detected/removed: {summary['duplicates_detected']}/{summary['duplicates_removed']}")
    print(f"Cleaned dataset: {result['processed_path']}")
    print(f"Quality report:  {result['quality_report_path']}")
    print(f"Profile report:  {result['profile_report_path']}")


if __name__ == "__main__":
    main()

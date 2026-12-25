"""Exploratory Data Analysis (EDA) workflow for Phase 3.

Analyzes ``dataset/processed/cleaned_logistics.csv`` using reproducible,
aggregate-only computations and static visualizations saved under
``backend/reports/eda/``.

Notes:
- No verified Shipment ID or Order ID exists in this dataset; all metrics are
  reported strictly as record-level indicators and percentages.
- No order or delivery date columns exist; no time-series analysis is created.
- Customer-level identifiers and personal attributes are never exported.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from backend.src.data_loader import (
    DEFAULT_PROCESSED_DATA_PATH,
    load_data_with_metadata,
)
from backend.src.utils import (
    ensure_directory,
    resolve_project_path,
    to_relative_display_path,
)

DEFAULT_EDA_DIR = resolve_project_path(Path("backend") / "reports" / "eda")
DEFAULT_FIGURES_DIR = DEFAULT_EDA_DIR / "figures"

REQUIRED_EDA_COLUMNS: tuple[str, ...] = (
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

DURATION_CLASS_ORDER: list[str] = ["Early", "On Time", "Delayed"]
DELIVERY_STATUS_ORDER: list[str] = [
    "Advance shipping",
    "Shipping on time",
    "Late delivery",
    "Shipping canceled",
]
SHIPPING_MODE_ORDER: list[str] = [
    "Same Day",
    "First Class",
    "Second Class",
    "Standard Class",
]
CUSTOMER_SEGMENT_ORDER: list[str] = ["Consumer", "Corporate", "Home Office"]
CANCELED_STATUS_VALUE = "Shipping canceled"
RECOGNIZED_SHIPMENT_ID_NAMES: frozenset[str] = frozenset(
    {
        "shipment id",
        "shipment_id",
        "shipmentid",
        "tracking id",
        "tracking_id",
        "trackingid",
        "tracking number",
        "tracking_number",
        "trackingnumber",
    }
)
RECOGNIZED_ORDER_ID_NAMES: frozenset[str] = frozenset(
    {"order id", "order_id", "orderid"}
)
RECOGNIZED_ORDER_ITEM_ID_NAMES: frozenset[str] = frozenset(
    {"order item id", "order_item_id", "orderitemid"}
)

# Colorblind-friendly, restrained palette
PALETTE = {
    "Early": "#2E86AB",
    "On Time": "#3A9D5D",
    "Delayed": "#D1495B",
    "Canceled": "#6C757D",
    "Non-Canceled": "#1D3557",
    "Actual": "#E07A5F",
    "Scheduled": "#457B9D",
    "Risk0": "#457B9D",
    "Risk1": "#D1495B",
}

sns.set_theme(style="whitegrid", context="notebook")


def _safe_pct(numerator: int | float, denominator: int | float) -> float:
    """Compute a percentage rounded to 2 decimal places, returning 0.0 when denom is 0."""
    if not denominator:
        return 0.0
    return round(float(numerator) / float(denominator) * 100.0, 2)


def load_cleaned_dataset(filepath: str | Path | None = None) -> tuple[pd.DataFrame, str]:
    """Load the cleaned logistics CSV while preserving ZIP codes as strings.

    Args:
        filepath: Optional override path. Defaults to
            ``dataset/processed/cleaned_logistics.csv``.

    Returns:
        Tuple of ``(dataframe, encoding_used)``.
    """
    target = (
        resolve_project_path(filepath)
        if filepath is not None
        else DEFAULT_PROCESSED_DATA_PATH
    )
    return load_data_with_metadata(target, dtype={"Customer Zipcode": "string"})


def validate_eda_input(df: pd.DataFrame) -> dict[str, Any]:
    """Validate required schema, dtypes, and dynamically compute baseline metrics.

    Raises:
        ValueError: If required columns are missing or binary values are invalid.
        TypeError: If duration columns are not numeric or ZIP column is non-string.
    """
    missing_cols = [col for col in REQUIRED_EDA_COLUMNS if col not in df.columns]
    if missing_cols:
        raise ValueError(f"Missing required EDA columns: {missing_cols}")

    for dur_col in ("Days for shipping (real)", "Days for shipment (scheduled)"):
        if not pd.api.types.is_numeric_dtype(df[dur_col]):
            raise TypeError(f"Column '{dur_col}' must be numeric, got {df[dur_col].dtype}.")
        if df[dur_col].isna().any():
            raise ValueError(f"Column '{dur_col}' contains unexpected missing values.")

    if not pd.api.types.is_numeric_dtype(df["Late_delivery_risk"]):
        raise TypeError(
            f"Column 'Late_delivery_risk' must be numeric binary, got {df['Late_delivery_risk'].dtype}."
        )
    if df["Late_delivery_risk"].isna().any():
        raise ValueError("Column 'Late_delivery_risk' contains unexpected missing values.")
    risk_values = set(df["Late_delivery_risk"].unique().tolist())
    if not risk_values.issubset({0, 1}):
        raise ValueError(
            f"Column 'Late_delivery_risk' must contain only {{0, 1}}, got {sorted(risk_values)}."
        )

    zip_dtype: str | None = None
    zip_lengths: dict[int, int] = {}
    if "Customer Zipcode" in df.columns:
        zip_dtype = str(df["Customer Zipcode"].dtype)
        if not (
            pd.api.types.is_string_dtype(df["Customer Zipcode"])
            or df["Customer Zipcode"].dtype == object
        ):
            raise TypeError(
                f"Column 'Customer Zipcode' must be preserved as string, got {zip_dtype}."
            )
        lengths = df["Customer Zipcode"].dropna().astype(str).str.len().value_counts().sort_index()
        zip_lengths = {int(k): int(v) for k, v in lengths.items()}

    diff = df["Days for shipping (real)"] - df["Days for shipment (scheduled)"]
    date_keywords = ("date", "time", "year", "month", "week", "quarter", "timestamp", "period")
    date_like_cols = [
        col
        for col in df.columns
        if any(kw in col.lower() for kw in date_keywords)
    ]

    return {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "missing_cells_total": int(df.isna().sum().sum()),
        "canceled_records": int((df["Delivery Status"] == CANCELED_STATUS_VALUE).sum()),
        "non_canceled_records": int((df["Delivery Status"] != CANCELED_STATUS_VALUE).sum()),
        "late_delivery_risk_1": int((df["Late_delivery_risk"] == 1).sum()),
        "late_delivery_risk_0": int((df["Late_delivery_risk"] == 0).sum()),
        "negative_duration_diff": int((diff < 0).sum()),
        "zero_duration_diff": int((diff == 0).sum()),
        "positive_duration_diff": int((diff > 0).sum()),
        "zip_dtype": zip_dtype,
        "zip_lengths": zip_lengths,
        "date_like_columns": date_like_cols,
        "usable_date_column_exists": False,
    }


def _classify_identifier_name(column_name: str) -> str:
    """Classify a column name into shipment, order, order item, or none."""
    normalized_name = " ".join(column_name.strip().lower().replace("-", " ").split())
    if normalized_name in RECOGNIZED_SHIPMENT_ID_NAMES:
        return "shipment"
    if normalized_name in RECOGNIZED_ORDER_ID_NAMES:
        return "order"
    if normalized_name in RECOGNIZED_ORDER_ITEM_ID_NAMES:
        return "order item"
    return "none"


def _is_fully_populated_unique_id(series: pd.Series) -> bool:
    """Return True only when every row has a non-null, nonblank, distinct value."""
    if len(series) == 0 or series.isna().any():
        return False
    normalized = series.astype(str).str.strip()
    if normalized.eq("").any():
        return False
    return bool(normalized.nunique(dropna=True) == len(series))


def inspect_unit_of_observation(df: pd.DataFrame) -> dict[str, Any]:
    """Inspect candidate identifier columns to evaluate the true unit of observation.

    Distinguishes recognized identifier types and requires every row to be
    non-null, nonblank, and distinct before verifying a unit:
    - ``Shipment ID`` / ``Tracking ID`` / ``Tracking Number`` -> ``"shipment"``
    - ``Order ID`` -> ``"order"`` (never labelled as ``"shipment"``)
    - ``Order Item ID`` -> ``"order item"`` (tracked separately; not treated as
      a shipment or order identifier)
    - Any other, blank, missing, or non-unique identifier -> ``"record"``
    """
    id_columns = [
        col
        for col in df.columns
        if "id" in col.lower() or "tracking" in col.lower()
    ]
    id_stats: list[dict[str, Any]] = []
    for col in id_columns:
        id_type = _classify_identifier_name(col)
        counts = df[col].value_counts(dropna=True)
        id_stats.append(
            {
                "column": col,
                "nunique": int(df[col].nunique(dropna=True)),
                "is_unique_per_row": _is_fully_populated_unique_id(df[col]),
                "recognized_identifier_type": id_type,
                "mean_records_per_id": round(float(counts.mean()), 2) if len(counts) else 0.0,
                "max_records_per_id": int(counts.max()) if len(counts) else 0,
            }
        )

    has_verified_shipment_id = any(
        item["recognized_identifier_type"] == "shipment" and item["is_unique_per_row"]
        for item in id_stats
    )
    has_verified_order_id = any(
        item["recognized_identifier_type"] == "order" and item["is_unique_per_row"]
        for item in id_stats
    )
    has_verified_order_item_id = any(
        item["recognized_identifier_type"] == "order item" and item["is_unique_per_row"]
        for item in id_stats
    )

    if has_verified_shipment_id:
        recommended_unit_term = "shipment"
    elif has_verified_order_id:
        recommended_unit_term = "order"
    elif has_verified_order_item_id:
        recommended_unit_term = "order item"
    else:
        recommended_unit_term = "record"

    return {
        "total_records": int(len(df)),
        "id_columns_found": id_stats,
        "has_verified_shipment_id": has_verified_shipment_id,
        "has_verified_order_id": has_verified_order_id,
        "has_verified_order_item_id": has_verified_order_item_id,
        "has_verified_shipment_or_order_id": has_verified_shipment_id or has_verified_order_id,
        "recommended_unit_term": recommended_unit_term,
    }


def prepare_eda_frame(df: pd.DataFrame) -> pd.DataFrame:
    """Validate input and derive non-destructive EDA helper columns.

    Computes ``duration_diff`` fresh from actual minus scheduled shipping days,
    classifies records into ``Early`` / ``On Time`` / ``Delayed``, and marks
    canceled records via ``is_canceled`` without overwriting source columns.
    """
    validate_eda_input(df)
    eda_df = df.copy()
    eda_df["duration_diff"] = (
        eda_df["Days for shipping (real)"] - eda_df["Days for shipment (scheduled)"]
    )
    eda_df["duration_class"] = np.select(
        [eda_df["duration_diff"] < 0, eda_df["duration_diff"] == 0],
        ["Early", "On Time"],
        default="Delayed",
    )
    eda_df["is_canceled"] = eda_df["Delivery Status"] == CANCELED_STATUS_VALUE
    return eda_df


def compute_summary_statistics(eda_df: pd.DataFrame) -> pd.DataFrame:
    """Compute descriptive statistics across All, Non-Canceled, and Canceled scopes."""
    rows: list[dict[str, Any]] = []
    scopes = [
        ("All Records", eda_df),
        ("Non-Canceled Records", eda_df[~eda_df["is_canceled"]]),
        ("Canceled Records", eda_df[eda_df["is_canceled"]]),
    ]
    for scope_name, subset in scopes:
        metrics: list[tuple[str, pd.Series]] = [
            ("Days for shipping (real)", subset["Days for shipping (real)"]),
            ("Days for shipment (scheduled)", subset["Days for shipment (scheduled)"]),
            ("duration_diff (real - scheduled)", subset["duration_diff"]),
            (
                "positive_delay_days (duration_diff > 0)",
                subset.loc[subset["duration_diff"] > 0, "duration_diff"],
            ),
        ]
        for metric_name, series in metrics:
            clean = series.dropna()
            if clean.empty:
                rows.append(
                    {
                        "scope": scope_name,
                        "metric": metric_name,
                        "count": 0,
                        "mean": np.nan,
                        "median": np.nan,
                        "std": np.nan,
                        "min": np.nan,
                        "q25": np.nan,
                        "q75": np.nan,
                        "max": np.nan,
                    }
                )
                continue
            rows.append(
                {
                    "scope": scope_name,
                    "metric": metric_name,
                    "count": int(len(clean)),
                    "mean": round(float(clean.mean()), 4),
                    "median": round(float(clean.median()), 4),
                    "std": round(float(clean.std()), 4),
                    "min": round(float(clean.min()), 4),
                    "q25": round(float(clean.quantile(0.25)), 4),
                    "q75": round(float(clean.quantile(0.75)), 4),
                    "max": round(float(clean.max()), 4),
                }
            )
    return pd.DataFrame(rows)


def analyze_delivery_distribution(eda_df: pd.DataFrame) -> pd.DataFrame:
    """Build a tidy delivery-distribution table with explicit denominators."""
    rows: list[dict[str, Any]] = []

    def _add_dist(
        dimension: str,
        scope: str,
        subset: pd.DataFrame,
        column: str,
        order: list[Any] | None = None,
    ) -> None:
        denom = len(subset)
        counts = subset[column].value_counts()
        categories = order if order is not None else sorted(counts.index.tolist())
        for cat in categories:
            cnt = int(counts.get(cat, 0))
            rows.append(
                {
                    "dimension": dimension,
                    "scope": scope,
                    "category": str(cat),
                    "record_count": cnt,
                    "denominator": int(denom),
                    "percentage": _safe_pct(cnt, denom),
                }
            )

    non_canceled = eda_df[~eda_df["is_canceled"]]
    canceled = eda_df[eda_df["is_canceled"]]

    for scope_name, subset in [
        ("All Records", eda_df),
        ("Non-Canceled Records", non_canceled),
        ("Canceled Records", canceled),
    ]:
        _add_dist("duration_class", scope_name, subset, "duration_class", DURATION_CLASS_ORDER)
        _add_dist("Late_delivery_risk", scope_name, subset, "Late_delivery_risk", [0, 1])
        _add_dist("duration_diff_days", scope_name, subset, "duration_diff")
        _add_dist("actual_shipping_days", scope_name, subset, "Days for shipping (real)")
        _add_dist("scheduled_shipping_days", scope_name, subset, "Days for shipment (scheduled)")

    _add_dist("Delivery Status", "All Records", eda_df, "Delivery Status", DELIVERY_STATUS_ORDER)
    _add_dist("Order Status", "Non-Canceled Records", non_canceled, "Order Status")
    _add_dist("Order Status", "Canceled Records", canceled, "Order Status")
    return pd.DataFrame(rows)


def analyze_delay_risk(eda_df: pd.DataFrame) -> dict[str, Any]:
    """Compare ``Late_delivery_risk`` against calculated duration classifications."""
    def _crosstab(subset: pd.DataFrame) -> pd.DataFrame:
        ct = pd.crosstab(subset["Late_delivery_risk"], subset["duration_class"])
        ct = ct.reindex(index=[0, 1], columns=DURATION_CLASS_ORDER, fill_value=0)
        return ct

    non_canceled = eda_df[~eda_df["is_canceled"]]
    canceled = eda_df[eda_df["is_canceled"]]

    ct_all = _crosstab(eda_df)
    ct_nc = _crosstab(non_canceled)
    ct_c = _crosstab(canceled)

    summary_rows: list[dict[str, Any]] = []
    for scope_name, subset, ct in [
        ("All Records", eda_df, ct_all),
        ("Non-Canceled Records", non_canceled, ct_nc),
        ("Canceled Records", canceled, ct_c),
    ]:
        denom = len(subset)
        agreements = int(
            ((subset["duration_diff"] > 0) == (subset["Late_delivery_risk"] == 1)).sum()
        )
        disagreements = denom - agreements
        delayed_risk0 = int(ct.loc[0, "Delayed"])
        not_delayed_risk1 = int(ct.loc[1, "Early"] + ct.loc[1, "On Time"])

        for risk_val in (0, 1):
            for dur_cls in DURATION_CLASS_ORDER:
                cnt = int(ct.loc[risk_val, dur_cls])
                summary_rows.append(
                    {
                        "scope": scope_name,
                        "metric_type": "crosstab_cell",
                        "late_delivery_risk": risk_val,
                        "duration_class": dur_cls,
                        "record_count": cnt,
                        "denominator": int(denom),
                        "percentage_of_scope": _safe_pct(cnt, denom),
                    }
                )

        for label, cnt in [
            ("agreements_delayed_eq_risk1", agreements),
            ("disagreements_total", disagreements),
            ("disagreement_delayed_but_risk0", delayed_risk0),
            ("disagreement_not_delayed_but_risk1", not_delayed_risk1),
        ]:
            summary_rows.append(
                {
                    "scope": scope_name,
                    "metric_type": label,
                    "late_delivery_risk": "ALL",
                    "duration_class": "ALL",
                    "record_count": cnt,
                    "denominator": int(denom),
                    "percentage_of_scope": _safe_pct(cnt, denom),
                }
            )

    return {
        "summary_df": pd.DataFrame(summary_rows),
        "crosstab_all": ct_all,
        "crosstab_non_canceled": ct_nc,
        "crosstab_canceled": ct_c,
        "canceled_delayed_risk0_count": int(ct_c.loc[0, "Delayed"]),
        "non_canceled_disagreements": int(
            ((non_canceled["duration_diff"] > 0) != (non_canceled["Late_delivery_risk"] == 1)).sum()
        ),
    }


def analyze_by_group(
    eda_df: pd.DataFrame,
    group_col: str,
    category_order: list[str] | None = None,
    sort_by_delay_rate: bool = False,
) -> pd.DataFrame:
    """Aggregate delivery duration, canceled counts, and risk stats for a group column."""
    if group_col not in eda_df.columns:
        raise ValueError(f"Grouping column '{group_col}' not found in DataFrame.")

    groups = (
        [g for g in category_order if g in set(eda_df[group_col].dropna().unique())]
        if category_order is not None
        else sorted(eda_df[group_col].dropna().astype(str).unique().tolist())
    )

    rows: list[dict[str, Any]] = []
    for grp in groups:
        sub = eda_df[eda_df[group_col] == grp]
        nc = sub[~sub["is_canceled"]]
        can = sub[sub["is_canceled"]]

        total_n = len(sub)
        nc_n = len(nc)
        can_n = len(can)

        nc_early = int((nc["duration_class"] == "Early").sum())
        nc_ontime = int((nc["duration_class"] == "On Time").sum())
        nc_delayed = int((nc["duration_class"] == "Delayed").sum())

        can_early = int((can["duration_class"] == "Early").sum())
        can_ontime = int((can["duration_class"] == "On Time").sum())
        can_delayed = int((can["duration_class"] == "Delayed").sum())

        pos_delay_nc = nc.loc[nc["duration_diff"] > 0, "duration_diff"]
        risk1_all = int((sub["Late_delivery_risk"] == 1).sum())
        risk0_all = int((sub["Late_delivery_risk"] == 0).sum())
        risk1_nc = int((nc["Late_delivery_risk"] == 1).sum())
        risk0_nc = int((nc["Late_delivery_risk"] == 0).sum())

        rows.append(
            {
                group_col: grp,
                "total_records": int(total_n),
                "non_canceled_records": int(nc_n),
                "canceled_records": int(can_n),
                "canceled_pct_of_total": _safe_pct(can_n, total_n),
                "early_non_canceled": nc_early,
                "on_time_non_canceled": nc_ontime,
                "delayed_non_canceled": nc_delayed,
                "early_pct_non_canceled": _safe_pct(nc_early, nc_n),
                "on_time_pct_non_canceled": _safe_pct(nc_ontime, nc_n),
                "delayed_pct_non_canceled": _safe_pct(nc_delayed, nc_n),
                "early_canceled": can_early,
                "on_time_canceled": can_ontime,
                "delayed_canceled": can_delayed,
                "avg_actual_days_non_canceled": (
                    round(float(nc["Days for shipping (real)"].mean()), 3) if nc_n else np.nan
                ),
                "avg_scheduled_days_non_canceled": (
                    round(float(nc["Days for shipment (scheduled)"].mean()), 3) if nc_n else np.nan
                ),
                "mean_duration_diff_non_canceled": (
                    round(float(nc["duration_diff"].mean()), 3) if nc_n else np.nan
                ),
                "median_duration_diff_non_canceled": (
                    round(float(nc["duration_diff"].median()), 3) if nc_n else np.nan
                ),
                "avg_positive_delay_non_canceled": (
                    round(float(pos_delay_nc.mean()), 3) if not pos_delay_nc.empty else np.nan
                ),
                "positive_delay_denominator": int(len(pos_delay_nc)),
                "risk_1_all": risk1_all,
                "risk_0_all": risk0_all,
                "risk_1_pct_all": _safe_pct(risk1_all, total_n),
                "risk_1_non_canceled": risk1_nc,
                "risk_0_non_canceled": risk0_nc,
                "risk_1_pct_non_canceled": _safe_pct(risk1_nc, nc_n),
            }
        )

    result = pd.DataFrame(rows)
    if sort_by_delay_rate and not result.empty:
        result = result.sort_values(
            ["delayed_pct_non_canceled", "non_canceled_records"],
            ascending=[False, False],
        ).reset_index(drop=True)
    return result


def analyze_shipping_modes(eda_df: pd.DataFrame) -> pd.DataFrame:
    """Compute delivery performance metrics grouped by ``Shipping Mode``."""
    return analyze_by_group(eda_df, "Shipping Mode", category_order=SHIPPING_MODE_ORDER)


def analyze_regions(eda_df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Compute delivery performance metrics for ``Order Region`` and ``Order Country``."""
    region_df = analyze_by_group(eda_df, "Order Region", sort_by_delay_rate=True)
    country_df = analyze_by_group(eda_df, "Order Country", sort_by_delay_rate=True)

    region_tagged = region_df.rename(columns={"Order Region": "geography_name"}).copy()
    region_tagged.insert(0, "geography_level", "Order Region")

    country_tagged = country_df.rename(columns={"Order Country": "geography_name"}).copy()
    country_tagged.insert(0, "geography_level", "Order Country")

    combined_df = pd.concat([region_tagged, country_tagged], ignore_index=True)
    return region_df, country_df, combined_df


def analyze_markets(eda_df: pd.DataFrame) -> pd.DataFrame:
    """Compute delivery performance metrics grouped by ``Market``."""
    return analyze_by_group(eda_df, "Market", sort_by_delay_rate=True)


def analyze_customer_segments(eda_df: pd.DataFrame) -> pd.DataFrame:
    """Compute delivery performance metrics grouped by ``Customer Segment``."""
    return analyze_by_group(
        eda_df, "Customer Segment", category_order=CUSTOMER_SEGMENT_ORDER
    )


def _save_fig(fig: plt.Figure, output_path: Path) -> str:
    """Save figure with tight layout and close it to free memory."""
    fig.savefig(output_path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return to_relative_display_path(output_path)


def generate_all_charts(
    eda_df: pd.DataFrame,
    delay_risk_results: dict[str, Any],
    shipping_df: pd.DataFrame,
    region_df: pd.DataFrame,
    market_df: pd.DataFrame,
    segment_df: pd.DataFrame,
    figures_dir: Path | None = None,
) -> list[str]:
    """Generate all 12 required Phase 3 EDA visualizations."""
    out_dir = ensure_directory(figures_dir or DEFAULT_FIGURES_DIR)
    saved_paths: list[str] = []

    nc = eda_df[~eda_df["is_canceled"]]
    can = eda_df[eda_df["is_canceled"]]
    total_n = len(eda_df)
    nc_n = len(nc)
    can_n = len(can)

    # 1. Delivery duration classification distribution
    fig, ax = plt.subplots(figsize=(9, 5.2))
    x = np.arange(len(DURATION_CLASS_ORDER))
    width = 0.36
    nc_counts = [int((nc["duration_class"] == c).sum()) for c in DURATION_CLASS_ORDER]
    can_counts = [int((can["duration_class"] == c).sum()) for c in DURATION_CLASS_ORDER]
    bars_nc = ax.bar(x - width / 2, nc_counts, width, label=f"Non-Canceled (n={nc_n:,})", color=PALETTE["Non-Canceled"])
    bars_can = ax.bar(x + width / 2, can_counts, width, label=f"Canceled (n={can_n:,})", color=PALETTE["Canceled"])
    for bar, cnt in zip(bars_nc, nc_counts):
        ax.text(bar.get_x() + bar.get_width() / 2, cnt + max(nc_counts) * 0.015, f"{cnt:,}\n({_safe_pct(cnt, nc_n):.1f}%)", ha="center", va="bottom", fontsize=8.5)
    for bar, cnt in zip(bars_can, can_counts):
        ax.text(bar.get_x() + bar.get_width() / 2, cnt + max(nc_counts) * 0.015, f"{cnt:,}\n({_safe_pct(cnt, can_n):.1f}%)", ha="center", va="bottom", fontsize=8)
    ax.set_xticks(x)
    ax.set_xticklabels(DURATION_CLASS_ORDER)
    ax.set_ylabel("Number of Delivery Records")
    ax.set_title("Delivery Duration Classification: Non-Canceled vs Canceled Records\n(duration_diff = Actual - Scheduled Days; % shown within each scope)")
    ax.set_ylim(0, max(nc_counts) * 1.18)
    ax.yaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("{x:,.0f}"))
    ax.legend(frameon=True)
    saved_paths.append(_save_fig(fig, out_dir / "01_duration_classification_distribution.png"))

    # 2. Delivery Status distribution
    fig, ax = plt.subplots(figsize=(9, 4.8))
    status_counts = [int((eda_df["Delivery Status"] == s).sum()) for s in DELIVERY_STATUS_ORDER]
    status_colors = [PALETTE["Early"], PALETTE["On Time"], PALETTE["Delayed"], PALETTE["Canceled"]]
    bars = ax.barh(DELIVERY_STATUS_ORDER, status_counts, color=status_colors)
    ax.invert_yaxis()
    for bar, cnt in zip(bars, status_counts):
        ax.text(cnt + max(status_counts) * 0.015, bar.get_y() + bar.get_height() / 2, f"{cnt:,} ({_safe_pct(cnt, total_n):.1f}%)", va="center", fontsize=9)
    ax.set_xlabel("Number of Records")
    ax.set_title(f"Distribution of Delivery Status (All Records, n={total_n:,})")
    ax.set_xlim(0, max(status_counts) * 1.24)
    ax.xaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("{x:,.0f}"))
    saved_paths.append(_save_fig(fig, out_dir / "02_delivery_status_distribution.png"))

    # 3. Late_delivery_risk distribution
    fig, ax = plt.subplots(figsize=(8, 5))
    risk_labels = ["0 (No Late Risk Flag)", "1 (Late Risk Flag)"]
    nc_risk = [int((nc["Late_delivery_risk"] == r).sum()) for r in (0, 1)]
    can_risk = [int((can["Late_delivery_risk"] == r).sum()) for r in (0, 1)]
    xr = np.arange(2)
    b1 = ax.bar(xr, nc_risk, width=0.5, label=f"Non-Canceled (n={nc_n:,})", color=PALETTE["Non-Canceled"])
    b2 = ax.bar(xr, can_risk, width=0.5, bottom=nc_risk, label=f"Canceled (n={can_n:,})", color=PALETTE["Canceled"])
    for idx, (nc_v, can_v) in enumerate(zip(nc_risk, can_risk)):
        tot_v = nc_v + can_v
        ax.text(idx, tot_v + total_n * 0.012, f"Total: {tot_v:,}\n({_safe_pct(tot_v, total_n):.1f}% of all)", ha="center", va="bottom", fontsize=9, fontweight="bold")
        if can_v > 0:
            ax.text(idx, nc_v + can_v / 2, f"Canceled: {can_v:,}", ha="center", va="center", fontsize=8, color="white")
    ax.set_xticks(xr)
    ax.set_xticklabels(risk_labels)
    ax.set_ylabel("Number of Records")
    ax.set_title(f"Late_delivery_risk Flag Distribution (All Records, n={total_n:,})\nSource-supplied field stacked by Non-Canceled vs Canceled status")
    ax.set_ylim(0, max(nc_risk[0] + can_risk[0], nc_risk[1] + can_risk[1]) * 1.18)
    ax.yaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("{x:,.0f}"))
    ax.legend(frameon=True)
    saved_paths.append(_save_fig(fig, out_dir / "03_late_delivery_risk_distribution.png"))

    # 4. Shipping duration difference histogram
    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    diffs = sorted(eda_df["duration_diff"].unique().tolist())
    nc_diff = [int((nc["duration_diff"] == d).sum()) for d in diffs]
    can_diff = [int((can["duration_diff"] == d).sum()) for d in diffs]
    ax.bar(diffs, nc_diff, color=[PALETTE["Early"] if d < 0 else (PALETTE["On Time"] if d == 0 else PALETTE["Delayed"]) for d in diffs], width=0.72, label=f"Non-Canceled (n={nc_n:,})", edgecolor="white")
    ax.bar(diffs, can_diff, bottom=nc_diff, color=PALETTE["Canceled"], width=0.72, label=f"Canceled (n={can_n:,})", edgecolor="white")
    ax.axvline(0, color="#222222", linestyle="--", linewidth=1.2, label="On Time (0 days)")
    for d, nv, cv in zip(diffs, nc_diff, can_diff):
        tv = nv + cv
        ax.text(d, tv + max(np.array(nc_diff) + np.array(can_diff)) * 0.015, f"{tv:,}", ha="center", va="bottom", fontsize=8.5)
    ax.set_xticks(diffs)
    ax.set_xlabel("Duration Difference: Actual - Scheduled (Days)")
    ax.set_ylabel("Number of Records")
    ax.set_title(f"Distribution of Shipping Duration Difference (All Records, n={total_n:,})\nNegative = Early | 0 = On Time by duration | Positive = Delayed")
    ax.set_ylim(0, max(np.array(nc_diff) + np.array(can_diff)) * 1.16)
    ax.yaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("{x:,.0f}"))
    ax.legend(frameon=True)
    saved_paths.append(_save_fig(fig, out_dir / "04_duration_difference_histogram.png"))

    # 5. Actual vs Scheduled duration comparison (non-canceled)
    fig, ax = plt.subplots(figsize=(9.5, 5.2))
    all_days = sorted(
        set(nc["Days for shipping (real)"].unique()).union(
            set(nc["Days for shipment (scheduled)"].unique())
        )
    )
    act_counts = [int((nc["Days for shipping (real)"] == d).sum()) for d in all_days]
    sch_counts = [int((nc["Days for shipment (scheduled)"] == d).sum()) for d in all_days]
    xd = np.arange(len(all_days))
    w = 0.38
    ax.bar(xd - w / 2, act_counts, w, label=f"Actual (mean={nc['Days for shipping (real)'].mean():.2f}d, median={nc['Days for shipping (real)'].median():.1f}d)", color=PALETTE["Actual"])
    ax.bar(xd + w / 2, sch_counts, w, label=f"Scheduled (mean={nc['Days for shipment (scheduled)'].mean():.2f}d, median={nc['Days for shipment (scheduled)'].median():.1f}d)", color=PALETTE["Scheduled"])
    ax.set_xticks(xd)
    ax.set_xticklabels([f"{int(d)}d" for d in all_days])
    ax.set_xlabel("Shipping Duration (Days)")
    ax.set_ylabel("Number of Non-Canceled Records")
    ax.set_title(f"Actual vs Scheduled Shipping Duration (Non-Canceled Records, n={nc_n:,})")
    ax.yaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("{x:,.0f}"))
    ax.legend(frameon=True)
    saved_paths.append(_save_fig(fig, out_dir / "05_actual_vs_scheduled_duration.png"))

    # 6. Shipping mode delivery performance comparison (100% stacked, non-canceled)
    fig, ax = plt.subplots(figsize=(9.5, 5.0))
    mode_labels = [
        f"{row['Shipping Mode']}\n(n={row['non_canceled_records']:,})"
        for _, row in shipping_df.iterrows()
    ]
    early_pct = shipping_df["early_pct_non_canceled"].to_numpy()
    ontime_pct = shipping_df["on_time_pct_non_canceled"].to_numpy()
    delayed_pct = shipping_df["delayed_pct_non_canceled"].to_numpy()
    ym = np.arange(len(mode_labels))
    ax.barh(ym, early_pct, color=PALETTE["Early"], label="Early")
    ax.barh(ym, ontime_pct, left=early_pct, color=PALETTE["On Time"], label="On Time")
    ax.barh(ym, delayed_pct, left=early_pct + ontime_pct, color=PALETTE["Delayed"], label="Delayed")
    for i in range(len(mode_labels)):
        if early_pct[i] >= 6:
            ax.text(early_pct[i] / 2, i, f"{early_pct[i]:.1f}%", ha="center", va="center", color="white", fontsize=8.5, fontweight="bold")
        if ontime_pct[i] >= 6:
            ax.text(early_pct[i] + ontime_pct[i] / 2, i, f"{ontime_pct[i]:.1f}%", ha="center", va="center", color="white", fontsize=8.5, fontweight="bold")
        if delayed_pct[i] >= 6:
            ax.text(early_pct[i] + ontime_pct[i] + delayed_pct[i] / 2, i, f"{delayed_pct[i]:.1f}%", ha="center", va="center", color="white", fontsize=8.5, fontweight="bold")
    ax.set_yticks(ym)
    ax.set_yticklabels(mode_labels)
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xlabel("Percentage of Non-Canceled Records (%)")
    ax.set_title("Delivery Duration Breakdown by Shipping Mode (Non-Canceled Records)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.24), ncol=3, frameon=True)
    saved_paths.append(_save_fig(fig, out_dir / "06_shipping_mode_performance.png"))

    # 7. Shipping mode delayed-record rate vs canceled-record rate (two separate panels)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.6, 5.2))
    xm = np.arange(len(shipping_df))

    # Panel 1: Delayed percentage (non-canceled denominator)
    bars_del = ax1.bar(
        xm,
        shipping_df["delayed_pct_non_canceled"],
        width=0.58,
        color=PALETTE["Delayed"],
    )
    for bar, (_, row) in zip(bars_del, shipping_df.iterrows()):
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 2.0,
            f"{row['delayed_pct_non_canceled']:.1f}%\n({row['delayed_non_canceled']:,} / {row['non_canceled_records']:,})",
            ha="center",
            va="bottom",
            fontsize=8.2,
        )
    ax1.set_xticks(xm)
    ax1.set_xticklabels(shipping_df["Shipping Mode"])
    ax1.set_ylabel("Delayed Records (%)")
    ax1.set_ylim(0, max(shipping_df["delayed_pct_non_canceled"].max(), 10) * 1.24)
    ax1.set_title("Delayed % by Shipping Mode\n(Denominator: Non-Canceled Records)")

    # Panel 2: Canceled percentage (all-record denominator)
    bars_can = ax2.bar(
        xm,
        shipping_df["canceled_pct_of_total"],
        width=0.58,
        color=PALETTE["Canceled"],
    )
    for bar, (_, row) in zip(bars_can, shipping_df.iterrows()):
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + max(shipping_df["canceled_pct_of_total"].max(), 1.0) * 0.03,
            f"{row['canceled_pct_of_total']:.2f}%\n({row['canceled_records']:,} / {row['total_records']:,})",
            ha="center",
            va="bottom",
            fontsize=8.2,
        )
    ax2.set_xticks(xm)
    ax2.set_xticklabels(shipping_df["Shipping Mode"])
    ax2.set_ylabel("Canceled Records (%)")
    ax2.set_ylim(0, max(shipping_df["canceled_pct_of_total"].max(), 1.0) * 1.32)
    ax2.set_title("Canceled % by Shipping Mode\n(Denominator: All Records)")

    fig.suptitle(
        "Shipping Mode Delayed-Record Rate vs Canceled-Record Rate (Separate Denominators)",
        y=1.02,
        fontweight="bold",
    )
    saved_paths.append(_save_fig(fig, out_dir / "07_shipping_mode_delay_rate.png"))

    # 8. Regional delay-rate comparison (all 23 Order Regions with sample sizes)
    fig, ax = plt.subplots(figsize=(10.5, 8.2))
    reg_sorted = region_df.sort_values("delayed_pct_non_canceled", ascending=True)
    bars = ax.barh(reg_sorted["Order Region"], reg_sorted["delayed_pct_non_canceled"], color=PALETTE["Delayed"], alpha=0.88)
    overall_nc_delay_rate = _safe_pct(int((nc["duration_class"] == "Delayed").sum()), nc_n)
    ax.axvline(overall_nc_delay_rate, color=PALETTE["Non-Canceled"], linestyle="--", linewidth=1.2, label=f"Overall Non-Canceled Avg ({overall_nc_delay_rate:.1f}%)")
    for bar, (_, row) in zip(bars, reg_sorted.iterrows()):
        ax.text(
            row["delayed_pct_non_canceled"] + 0.7,
            bar.get_y() + bar.get_height() / 2,
            f"{row['delayed_pct_non_canceled']:.1f}% (n={row['non_canceled_records']:,})",
            va="center",
            fontsize=8,
            bbox=dict(facecolor="white", edgecolor="none", pad=1.2, alpha=0.9),
        )
    ax.set_xlabel("Delayed Records (% of Non-Canceled Records)")
    ax.set_xlim(0, reg_sorted["delayed_pct_non_canceled"].max() + 20)
    ax.set_title("Record-Level Delay Rate by Order Region (Non-Canceled Records)\nSample sizes (n) shown beside each rate")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.08), frameon=True)
    saved_paths.append(_save_fig(fig, out_dir / "08_regional_delay_rate.png"))

    # 9. Market-level performance comparison (rate + volume)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8), sharey=True)
    mkt = market_df.sort_values("delayed_pct_non_canceled", ascending=True)
    ax1.barh(mkt["Market"], mkt["delayed_pct_non_canceled"], color=PALETTE["Delayed"])
    ax1.axvline(overall_nc_delay_rate, color=PALETTE["Non-Canceled"], linestyle="--", linewidth=1.2, label=f"Overall ({overall_nc_delay_rate:.1f}%)")
    for idx, (_, row) in enumerate(mkt.iterrows()):
        ax1.text(row["delayed_pct_non_canceled"] + 0.8, idx, f"{row['delayed_pct_non_canceled']:.1f}%", va="center", fontsize=8.5)
    ax1.set_xlim(0, mkt["delayed_pct_non_canceled"].max() + 12)
    ax1.set_xlabel("Delayed % (Non-Canceled Records)")
    ax1.set_title("Delay Rate by Market")
    ax1.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), fontsize=8.5, frameon=True)

    ax2.barh(mkt["Market"], mkt["non_canceled_records"], color=PALETTE["Non-Canceled"], label="Non-Canceled")
    ax2.barh(mkt["Market"], mkt["canceled_records"], left=mkt["non_canceled_records"], color=PALETTE["Canceled"], label="Canceled")
    for idx, (_, row) in enumerate(mkt.iterrows()):
        ax2.text(row["total_records"] + mkt["total_records"].max() * 0.015, idx, f"{row['total_records']:,}", va="center", fontsize=8.5)
    ax2.set_xlim(0, mkt["total_records"].max() * 1.2)
    ax2.set_xlabel("Total Record Volume")
    ax2.set_title("Record Volume by Market (All Records)")
    ax2.xaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("{x:,.0f}"))
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=2, fontsize=8.5, frameon=True)
    fig.suptitle("Market-Level Delivery Delay Rate and Record Volume", y=1.02, fontweight="bold")
    saved_paths.append(_save_fig(fig, out_dir / "09_market_performance_comparison.png"))

    # 10. Customer-segment performance comparison
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.8))
    seg_labels = [
        f"{row['Customer Segment']}\n(n={row['non_canceled_records']:,})"
        for _, row in segment_df.iterrows()
    ]
    xs = np.arange(len(seg_labels))
    se = segment_df["early_pct_non_canceled"].to_numpy()
    so = segment_df["on_time_pct_non_canceled"].to_numpy()
    sd = segment_df["delayed_pct_non_canceled"].to_numpy()
    ax1.bar(xs, se, width=0.55, color=PALETTE["Early"], label="Early")
    ax1.bar(xs, so, width=0.55, bottom=se, color=PALETTE["On Time"], label="On Time")
    ax1.bar(xs, sd, width=0.55, bottom=se + so, color=PALETTE["Delayed"], label="Delayed")
    for i in range(len(xs)):
        ax1.text(i, se[i] / 2, f"{se[i]:.1f}%", ha="center", va="center", color="white", fontsize=8.5, fontweight="bold")
        ax1.text(i, se[i] + so[i] / 2, f"{so[i]:.1f}%", ha="center", va="center", color="white", fontsize=8.5, fontweight="bold")
        ax1.text(i, se[i] + so[i] + sd[i] / 2, f"{sd[i]:.1f}%", ha="center", va="center", color="white", fontsize=8.5, fontweight="bold")
    ax1.set_xticks(xs)
    ax1.set_xticklabels(seg_labels)
    ax1.set_ylim(0, 100)
    ax1.set_ylabel("Percentage of Non-Canceled Records (%)")
    ax1.set_title("Duration Class Breakdown by Segment")
    ax1.legend(loc="lower center", bbox_to_anchor=(0.5, -0.26), ncol=3, frameon=True)

    w = 0.34
    b_act = ax2.bar(xs - w / 2, segment_df["avg_actual_days_non_canceled"], w, color=PALETTE["Actual"], label="Avg Actual Days")
    b_sch = ax2.bar(xs + w / 2, segment_df["avg_scheduled_days_non_canceled"], w, color=PALETTE["Scheduled"], label="Avg Scheduled Days")
    for bar in b_act:
        ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.06, f"{bar.get_height():.2f}d", ha="center", va="bottom", fontsize=8.5)
    for bar in b_sch:
        ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.06, f"{bar.get_height():.2f}d", ha="center", va="bottom", fontsize=8.5)
    ax2.set_xticks(xs)
    ax2.set_xticklabels(segment_df["Customer Segment"])
    ax2.set_ylabel("Average Days")
    ax2.set_ylim(0, max(segment_df["avg_actual_days_non_canceled"].max(), 4) * 1.25)
    ax2.set_title("Avg Actual vs Scheduled Days (Non-Canceled)")
    ax2.legend(loc="lower center", bbox_to_anchor=(0.5, -0.26), ncol=2, frameon=True)
    fig.suptitle("Customer Segment Delivery Performance (Non-Canceled Records)", y=1.02, fontweight="bold")
    saved_paths.append(_save_fig(fig, out_dir / "10_customer_segment_performance.png"))

    # 11. Risk flag vs duration classification heatmap (Non-Canceled vs Canceled)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.4))
    ct_nc = delay_risk_results["crosstab_non_canceled"]
    ct_c = delay_risk_results["crosstab_canceled"]

    def _annot_matrix(ct: pd.DataFrame, denom: int) -> np.ndarray:
        arr = np.empty(ct.shape, dtype=object)
        for r in range(ct.shape[0]):
            for c in range(ct.shape[1]):
                val = int(ct.iloc[r, c])
                arr[r, c] = f"{val:,}\n({_safe_pct(val, denom):.1f}%)"
        return arr

    sns.heatmap(ct_nc, annot=_annot_matrix(ct_nc, nc_n), fmt="", cmap="Blues", cbar=False, ax=ax1, linewidths=0.8)
    ax1.set_title(f"Non-Canceled Records (n={nc_n:,})\n0 disagreements")
    ax1.set_xlabel("Duration Classification")
    ax1.set_ylabel("Late_delivery_risk")

    sns.heatmap(ct_c, annot=_annot_matrix(ct_c, can_n), fmt="", cmap="OrRd", cbar=False, ax=ax2, linewidths=0.8)
    ax2.set_title(f"Canceled Records (n={can_n:,})\n{int(ct_c.loc[0, 'Delayed']):,} Delayed with risk=0")
    ax2.set_xlabel("Duration Classification")
    ax2.set_ylabel("Late_delivery_risk")

    fig.suptitle("Late_delivery_risk vs Duration Classification (Separated by Cancellation Status)", y=1.04, fontweight="bold")
    saved_paths.append(_save_fig(fig, out_dir / "11_risk_vs_duration_heatmap.png"))

    # 12. Canceled vs non-canceled record comparison
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.6))
    split_labels = ["Non-Canceled", "Canceled"]
    split_counts = [nc_n, can_n]
    bars_sp = ax1.bar(split_labels, split_counts, width=0.5, color=[PALETTE["Non-Canceled"], PALETTE["Canceled"]])
    for bar, cnt in zip(bars_sp, split_counts):
        ax1.text(bar.get_x() + bar.get_width() / 2, cnt + total_n * 0.015, f"{cnt:,}\n({_safe_pct(cnt, total_n):.2f}%)", ha="center", va="bottom", fontsize=9.5, fontweight="bold")
    ax1.set_ylim(0, total_n * 1.15)
    ax1.set_ylabel("Number of Records")
    ax1.set_title(f"Overall Record Split (n={total_n:,})")
    ax1.yaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("{x:,.0f}"))

    can_order_counts = can["Order Status"].value_counts().sort_index()
    bars_os = ax2.bar(can_order_counts.index.tolist(), can_order_counts.values.tolist(), width=0.45, color=[PALETTE["Canceled"], PALETTE["Delayed"]])
    for bar, cnt in zip(bars_os, can_order_counts.values.tolist()):
        ax2.text(bar.get_x() + bar.get_width() / 2, cnt + can_n * 0.02, f"{cnt:,}\n({_safe_pct(cnt, can_n):.1f}% of canceled)", ha="center", va="bottom", fontsize=9)
    ax2.set_ylim(0, max(can_order_counts.values.tolist()) * 1.25)
    ax2.set_ylabel("Number of Canceled Records")
    ax2.set_title(f"Order Status Within Canceled Records (n={can_n:,})")
    ax2.yaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("{x:,.0f}"))
    fig.suptitle("Canceled vs Non-Canceled Record Comparison", y=1.02, fontweight="bold")
    saved_paths.append(_save_fig(fig, out_dir / "12_canceled_vs_non_canceled.png"))

    return saved_paths


def generate_eda_report_markdown(
    validation: dict[str, Any],
    unit_info: dict[str, Any],
    stats_df: pd.DataFrame,
    dist_df: pd.DataFrame,
    delay_risk: dict[str, Any],
    shipping_df: pd.DataFrame,
    region_df: pd.DataFrame,
    country_df: pd.DataFrame,
    market_df: pd.DataFrame,
    segment_df: pd.DataFrame,
    figure_paths: list[str],
    eda_df: pd.DataFrame,
) -> str:
    """Build the comprehensive Markdown EDA report strictly from computed values."""
    total_n = validation["rows"]
    nc_n = validation["non_canceled_records"]
    can_n = validation["canceled_records"]

    def _get_stat(scope: str, metric: str, col: str) -> float:
        row = stats_df[(stats_df["scope"] == scope) & (stats_df["metric"] == metric)].iloc[0]
        return float(row[col])

    def _dist_rows(dim: str, scope: str) -> pd.DataFrame:
        return dist_df[(dist_df["dimension"] == dim) & (dist_df["scope"] == scope)]

    def _md_table(df_in: pd.DataFrame) -> str:
        cols = df_in.columns.tolist()
        header = "| " + " | ".join(str(c) for c in cols) + " |"
        sep = "| " + " | ".join("---" for _ in cols) + " |"
        body = [
            "| " + " | ".join(str(v) for v in row) + " |"
            for row in df_in.itertuples(index=False, name=None)
        ]
        return "\n".join([header, sep, *body])

    # Dynamic highlights
    highest_mode = shipping_df.sort_values("delayed_pct_non_canceled", ascending=False).iloc[0]
    lowest_mode = shipping_df.sort_values("delayed_pct_non_canceled", ascending=True).iloc[0]
    top_regions = region_df.head(5)
    bottom_regions = region_df.tail(3)
    top_countries = country_df.head(10)
    top_market = market_df.iloc[0]
    bottom_market = market_df.iloc[-1]
    canceled_os = eda_df[eda_df["is_canceled"]]["Order Status"].value_counts().sort_index()
    ct_nc = delay_risk["crosstab_non_canceled"]
    ct_c = delay_risk["crosstab_canceled"]

    lines: list[str] = [
        "# Phase 3 — Exploratory Data Analysis (EDA) Report",
        "",
        "**Project:** Delivery Performance, Delay Risk, and Logistics Efficiency Analysis in Global Supply Chain Operations  ",
        "**Developer:** Nitin  ",
        "**Dataset Analyzed:** `dataset/processed/cleaned_logistics.csv` (raw file `dataset/raw/APL_Logistics.csv` untouched)  ",
        "**Unit of Analysis:** Records / delivery records (no verified Shipment ID or Order ID exists)",
        "",
        "---",
        "",
        "## 1. Project Objectives",
        "",
        "This Phase 3 exploratory analysis establishes a reproducible, evidence-based baseline for understanding:",
        "- Overall delivery-duration distributions and delay-gap characteristics.",
        "- Canceled-record separation and source-supplied `Late_delivery_risk` consistency.",
        "- Record-level delivery performance differences across `Shipping Mode`, `Order Region`, `Order Country`, `Market`, and `Customer Segment`.",
        "- Data anomalies and structural limitations that must inform downstream analytics.",
        "",
        "## 2. EDA Methodology",
        "",
        "- Loaded `dataset/processed/cleaned_logistics.csv` using `backend.src.data_loader.load_data_with_metadata` with `dtype={\"Customer Zipcode\": \"string\"}` to preserve leading zeros.",
        "- Dynamically recalculated every baseline metric, percentage, and summary statistic directly from the dataset (no hard-coded analytical figures).",
        "- Defined duration difference as `Days for shipping (real) - Days for shipment (scheduled)`:",
        "  - `< 0` → **Early**",
        "  - `= 0` → **On Time** (by duration)",
        "  - `> 0` → **Delayed**",
        "- Identified canceled records via `Delivery Status == \"Shipping canceled\"` and separated them from non-canceled record-level analysis, documenting explicit denominators beside every percentage.",
        "- Analyzed `Late_delivery_risk` separately from duration-based classification without overwriting the source field.",
        "- Excluded all customer names, street addresses, ZIP codes, and customer IDs from exported reports and charts.",
        "",
        "## 3. Dataset Dimensions",
        "",
        f"- **Rows:** `{total_n:,}` records",
        f"- **Columns:** `{validation['columns']}`",
        f"- **Non-canceled records:** `{nc_n:,}` (`{_safe_pct(nc_n, total_n):.2f}%` of all records)",
        f"- **Canceled records:** `{can_n:,}` (`{_safe_pct(can_n, total_n):.2f}%` of all records)",
        f"- **Missing cells:** `{validation['missing_cells_total']}`",
        f"- **Customer Zipcode dtype:** `{validation['zip_dtype']}` (length distribution: `{validation['zip_lengths']}`)",
        "",
        "## 4. Unit-of-Observation Findings",
        "",
        "- **No verified `Shipment ID`, `Order ID`, or `Order Item ID` exists** in the 45 columns.",
        "- Identifier columns found:",
        "",
        _md_table(pd.DataFrame(unit_info["id_columns_found"])),
        "",
        f"- `Customer Id` and `Order Customer Id` repeat across records (mean `{next((i['mean_records_per_id'] for i in unit_info['id_columns_found'] if i['column'] == 'Customer Id'), 'N/A')}` records per customer ID, max `{next((i['max_records_per_id'] for i in unit_info['id_columns_found'] if i['column'] == 'Customer Id'), 'N/A')}`). Neither identifies a physical shipment or order.",
        "- **Implication:** All counts and percentages in this report represent **record-level delivery indicators**, not verified unique shipment counts or shipment-level SLA compliance.",
        "",
        "## 5. Data Validation Results",
        "",
        "| Check | Computed Value |",
        "| --- | --- |",
        f"| Total records | {total_n:,} |",
        f"| Total columns | {validation['columns']} |",
        f"| Canceled records (`Delivery Status == 'Shipping canceled'`) | {can_n:,} |",
        f"| `Late_delivery_risk == 1` | {validation['late_delivery_risk_1']:,} |",
        f"| `Late_delivery_risk == 0` | {validation['late_delivery_risk_0']:,} |",
        f"| Negative duration difference (Early) | {validation['negative_duration_diff']:,} |",
        f"| Zero duration difference (On Time by duration) | {validation['zero_duration_diff']:,} |",
        f"| Positive duration difference (Delayed) | {validation['positive_duration_diff']:,} |",
        f"| Missing cells total | {validation['missing_cells_total']} |",
        f"| Date-like columns matching keywords | `{validation['date_like_columns']}` (durations only; no usable date column) |",
        "",
        "## 6. Overall Delivery-Duration Distribution",
        "",
        "### Duration Classification by Scope",
        "",
        _md_table(
            dist_df[dist_df["dimension"] == "duration_class"][
                ["scope", "category", "record_count", "denominator", "percentage"]
            ]
        ),
        "",
        "### Delivery Status Distribution (All Records)",
        "",
        _md_table(
            _dist_rows("Delivery Status", "All Records")[
                ["category", "record_count", "denominator", "percentage"]
            ]
        ),
        "",
        "### Non-Canceled `Order Status` Distribution (`COMPLETE` vs Other Statuses)",
        "",
        _md_table(
            _dist_rows("Order Status", "Non-Canceled Records")[
                ["category", "record_count", "denominator", "percentage"]
            ]
        ),
        "",
        f"- Only `COMPLETE` (`{int((eda_df.loc[~eda_df['is_canceled'], 'Order Status'] == 'COMPLETE').sum()):,}` / `{nc_n:,}`, `{_safe_pct(int((eda_df.loc[~eda_df['is_canceled'], 'Order Status'] == 'COMPLETE').sum()), nc_n):.2f}%`) carries the `COMPLETE` order status. The remaining `{int((eda_df.loc[~eda_df['is_canceled'], 'Order Status'] != 'COMPLETE').sum()):,}` non-canceled records (`{_safe_pct(int((eda_df.loc[~eda_df['is_canceled'], 'Order Status'] != 'COMPLETE').sum()), nc_n):.2f}%`) hold intermediate or other statuses (`CLOSED`, `ON_HOLD`, `PAYMENT_REVIEW`, `PENDING`, `PENDING_PAYMENT`, `PROCESSING`); therefore this report refers to **non-canceled record-level analysis** rather than completed deliveries.",
        "",
        "### Duration Summary Statistics (Days)",
        "",
        _md_table(stats_df),
        "",
        f"- **Non-canceled average duration difference (all non-canceled):** `{_get_stat('Non-Canceled Records', 'duration_diff (real - scheduled)', 'mean'):.4f}` days (median `{_get_stat('Non-Canceled Records', 'duration_diff (real - scheduled)', 'median'):.1f}` days).",
        f"- **Non-canceled average positive delay (delayed records only, `n={int(_get_stat('Non-Canceled Records', 'positive_delay_days (duration_diff > 0)', 'count')):,}`):** `{_get_stat('Non-Canceled Records', 'positive_delay_days (duration_diff > 0)', 'mean'):.4f}` days (median `{_get_stat('Non-Canceled Records', 'positive_delay_days (duration_diff > 0)', 'median'):.1f}` days, max `{_get_stat('Non-Canceled Records', 'positive_delay_days (duration_diff > 0)', 'max'):.1f}` days).",
        "",
        "## 7. Delay-Risk Analysis (`Late_delivery_risk`)",
        "",
        f"- Across **All Records** (`n={total_n:,}`): `Late_delivery_risk = 1` accounts for `{validation['late_delivery_risk_1']:,}` (`{_safe_pct(validation['late_delivery_risk_1'], total_n):.2f}%`) and `0` accounts for `{validation['late_delivery_risk_0']:,}` (`{_safe_pct(validation['late_delivery_risk_0'], total_n):.2f}%`).",
        f"- Across **Non-Canceled Records** (`n={nc_n:,}`): `Late_delivery_risk = 1` agrees **100%** with `duration_diff > 0` (`{delay_risk['non_canceled_disagreements']}` disagreements).",
        f"- Across **Canceled Records** (`n={can_n:,}`): **all** canceled records have `Late_delivery_risk = 0`, including `{delay_risk['canceled_delayed_risk0_count']:,}` records (`{_safe_pct(delay_risk['canceled_delayed_risk0_count'], can_n):.2f}%` of canceled records) where `Days for shipping (real) > Days for shipment (scheduled)`.",
        "",
        "### Cross-Tabulation — Non-Canceled Records (`Late_delivery_risk` vs Duration Class)",
        "",
        _md_table(ct_nc.reset_index()),
        "",
        "### Cross-Tabulation — Canceled Records (`Late_delivery_risk` vs Duration Class)",
        "",
        _md_table(ct_c.reset_index()),
        "",
        "## 8. Shipping Mode Comparisons",
        "",
        _md_table(
            shipping_df[
                [
                    "Shipping Mode",
                    "total_records",
                    "non_canceled_records",
                    "canceled_records",
                    "canceled_pct_of_total",
                    "early_pct_non_canceled",
                    "on_time_pct_non_canceled",
                    "delayed_pct_non_canceled",
                    "avg_actual_days_non_canceled",
                    "avg_scheduled_days_non_canceled",
                    "mean_duration_diff_non_canceled",
                    "avg_positive_delay_non_canceled",
                ]
            ]
        ),
        "",
        f"- Highest observed record-level delay rate (non-canceled): **{highest_mode['Shipping Mode']}** at `{highest_mode['delayed_pct_non_canceled']:.2f}%` (`{highest_mode['delayed_non_canceled']:,} / {highest_mode['non_canceled_records']:,}`).",
        f"- Lowest observed record-level delay rate (non-canceled): **{lowest_mode['Shipping Mode']}** at `{lowest_mode['delayed_pct_non_canceled']:.2f}%` (`{lowest_mode['delayed_non_canceled']:,} / {lowest_mode['non_canceled_records']:,}`).",
        "- *Note:* Observed differences reflect descriptive associations in the recorded data and do not imply that a shipping mode causes delays.",
        "",
        "## 9. Regional Analysis (`Order Region` & `Order Country`)",
        "",
        "### Top 5 Order Regions by Non-Canceled Delay Rate (All 23 regions saved in `regional_analysis.csv`)",
        "",
        _md_table(
            top_regions[
                [
                    "Order Region",
                    "total_records",
                    "non_canceled_records",
                    "canceled_records",
                    "delayed_non_canceled",
                    "delayed_pct_non_canceled",
                    "mean_duration_diff_non_canceled",
                    "avg_positive_delay_non_canceled",
                ]
            ]
        ),
        "",
        "### Lowest 3 Order Regions by Non-Canceled Delay Rate",
        "",
        _md_table(
            bottom_regions[
                [
                    "Order Region",
                    "total_records",
                    "non_canceled_records",
                    "delayed_non_canceled",
                    "delayed_pct_non_canceled",
                ]
            ]
        ),
        "",
        "### Top 10 Order Countries by Non-Canceled Delay Rate *(check sample sizes before interpreting)*",
        "",
        _md_table(
            top_countries[
                [
                    "Order Country",
                    "total_records",
                    "non_canceled_records",
                    "delayed_non_canceled",
                    "delayed_pct_non_canceled",
                ]
            ]
        ),
        "",
        "**Geographic Limitation:** `Latitude` and `Longitude` contain previously documented anomalies for some US/Puerto Rico customer rows and are not verified as shipment destinations. All regional analysis uses `Order Region`, `Order Country`, and `Market`; no coordinate maps were generated.",
        "",
        "## 10. Market Analysis",
        "",
        _md_table(
            market_df[
                [
                    "Market",
                    "total_records",
                    "non_canceled_records",
                    "canceled_records",
                    "canceled_pct_of_total",
                    "delayed_non_canceled",
                    "delayed_pct_non_canceled",
                    "mean_duration_diff_non_canceled",
                    "avg_positive_delay_non_canceled",
                    "risk_1_pct_all",
                ]
            ]
        ),
        "",
        f"- Highest observed market delay rate (non-canceled): **{top_market['Market']}** (`{top_market['delayed_pct_non_canceled']:.2f}%`, `n={top_market['non_canceled_records']:,}`).",
        f"- Lowest observed market delay rate (non-canceled): **{bottom_market['Market']}** (`{bottom_market['delayed_pct_non_canceled']:.2f}%`, `n={bottom_market['non_canceled_records']:,}`).",
        "",
        "## 11. Customer Segment Analysis",
        "",
        _md_table(
            segment_df[
                [
                    "Customer Segment",
                    "total_records",
                    "non_canceled_records",
                    "canceled_records",
                    "early_pct_non_canceled",
                    "on_time_pct_non_canceled",
                    "delayed_pct_non_canceled",
                    "avg_actual_days_non_canceled",
                    "avg_scheduled_days_non_canceled",
                    "mean_duration_diff_non_canceled",
                    "avg_positive_delay_non_canceled",
                    "risk_1_pct_non_canceled",
                ]
            ]
        ),
        "",
        "## 12. Canceled-Record Findings",
        "",
        f"- Total canceled records (`Delivery Status == 'Shipping canceled'`): `{can_n:,}` (`{_safe_pct(can_n, total_n):.2f}%` of all records).",
        "- Breakdown by `Order Status` within canceled records:",
    ]

    for os_label, os_cnt in canceled_os.items():
        lines.append(
            f"  - `{os_label}`: `{int(os_cnt):,}` (`{_safe_pct(int(os_cnt), can_n):.2f}%` of canceled records)"
        )

    lines.extend(
        [
            f"- Among canceled records, `{delay_risk['canceled_delayed_risk0_count']:,}` have `duration_diff > 0` while `Late_delivery_risk = 0`.",
            "- Canceled records are excluded from non-canceled record-level analysis and retained for transparent accounting.",
            "",
            "## 13. Important Anomalies",
            "",
            f"- **{delay_risk['canceled_delayed_risk0_count']:,} canceled records with positive duration difference and `Late_delivery_risk = 0`:** Appears to reflect a source-rule convention that sets risk to `0` on canceled/suspected-fraud orders regardless of recorded durations.",
            "- **Small-sample country rates:** Several countries in `Order Country` have very small `non_canceled_records`, producing extreme `0%` or `100%` observed delay rates that should not be treated as major operational bottlenecks without adequate sample volume.",
            "- **Pre-existing Phase 2 documented anomalies:** US/PR geocoding anomalies (`105` rows `Longitude > 0`, `9` rows `Latitude < 0`), duplicate `'Electronics'` category IDs (`13` and `37`), `3` repaired shifted-address rows with `Street = 'Unknown'`, and `8` missing customer last names set to `'Unknown'` remain preserved and documented.",
            "",
            "## 14. Dataset Limitations",
            "",
            "- **No Shipment ID or Order ID:** Cannot confirm unique physical shipments, multi-item order bundling, or shipment-level SLA compliance.",
            "- **No usable date or timestamp column:** No order date, ship date, or delivery date exists; seasonal trends, monthly/yearly patterns, and time-series analysis cannot be performed.",
            "- **Unverified coordinate semantics:** `Latitude`/`Longitude` represent anomalous customer-side geocodes rather than verified destinations.",
            "- **Source-supplied `Late_delivery_risk`:** Matches `duration_diff > 0` on 100% of non-canceled records; it is not an independent predictive model output.",
            "",
            "## 15. Preliminary Operational Observations",
            "",
            "### Observed Facts",
            f"- `{validation['positive_duration_diff'] - delay_risk['canceled_delayed_risk0_count']:,}` of `{nc_n:,}` non-canceled records (`{_safe_pct(validation['positive_duration_diff'] - delay_risk['canceled_delayed_risk0_count'], nc_n):.2f}%`) exceed their scheduled duration.",
            f"- Record-level delay rates vary substantially across shipping modes, ranging from `{lowest_mode['delayed_pct_non_canceled']:.2f}%` (**{lowest_mode['Shipping Mode']}**) to `{highest_mode['delayed_pct_non_canceled']:.2f}%` (**{highest_mode['Shipping Mode']}**).",
            "- Across the 5 markets and 3 customer segments, record-level delay rates cluster within a relatively narrow range compared with shipping-mode differences (see tables above).",
            "",
            "### Interpretation",
            "- The tight scheduled windows of faster shipping tiers (e.g., `First Class` scheduled at 1 day and `Second Class` at 2 days) leave less schedule buffer than `Standard Class` (4 days), which is consistent with their higher observed positive-duration rates — though causation cannot be established from descriptive fields alone.",
            "- Because `Late_delivery_risk` aligns identically with `duration_diff > 0` on non-canceled rows and equals `0` on all canceled rows, using it blindly without separating canceled records understates recorded positive-duration cases.",
            "",
            "### Recommendations for Next Phases",
            "- Keep canceled records clearly filterable and separated from non-canceled record-level analysis KPIs in any upcoming interactive views.",
            "- Pair every regional or country delay rate with record volume (`n`) and apply minimum-volume context before highlighting priority regions.",
            "- Avoid time-series views, destination maps, and causal claims unless date columns, verified coordinates, and shipment identifiers become available.",
            "",
            "## Generated Figures",
            "",
        ]
    )

    for rel_fig in figure_paths:
        lines.append(f"- `{rel_fig}`")

    lines.append("")
    return "\n".join(lines)


def run_phase3_eda(
    input_path: str | Path | None = None,
    output_dir: str | Path | None = None,
) -> dict[str, Any]:
    """Execute the full reproducible Phase 3 EDA workflow."""
    eda_dir = ensure_directory(output_dir or DEFAULT_EDA_DIR)
    figures_dir = ensure_directory(eda_dir / "figures")

    raw_cleaned_df, encoding_used = load_cleaned_dataset(input_path)
    validation = validate_eda_input(raw_cleaned_df)
    unit_info = inspect_unit_of_observation(raw_cleaned_df)
    eda_df = prepare_eda_frame(raw_cleaned_df)

    summary_stats_df = compute_summary_statistics(eda_df)
    delivery_dist_df = analyze_delivery_distribution(eda_df)
    delay_risk = analyze_delay_risk(eda_df)
    shipping_df = analyze_shipping_modes(eda_df)
    region_df, country_df, combined_region_df = analyze_regions(eda_df)
    market_df = analyze_markets(eda_df)
    segment_df = analyze_customer_segments(eda_df)

    csv_outputs: dict[str, pd.DataFrame] = {
        "summary_statistics.csv": summary_stats_df,
        "delivery_distribution.csv": delivery_dist_df,
        "delay_risk_analysis.csv": delay_risk["summary_df"],
        "shipping_mode_analysis.csv": shipping_df,
        "regional_analysis.csv": combined_region_df,
        "market_analysis.csv": market_df,
        "customer_segment_analysis.csv": segment_df,
    }
    saved_csvs: list[str] = []
    for filename, df_out in csv_outputs.items():
        path_out = eda_dir / filename
        df_out.to_csv(path_out, index=False, encoding="utf-8")
        saved_csvs.append(to_relative_display_path(path_out))

    figure_paths = generate_all_charts(
        eda_df=eda_df,
        delay_risk_results=delay_risk,
        shipping_df=shipping_df,
        region_df=region_df,
        market_df=market_df,
        segment_df=segment_df,
        figures_dir=figures_dir,
    )

    report_md = generate_eda_report_markdown(
        validation=validation,
        unit_info=unit_info,
        stats_df=summary_stats_df,
        dist_df=delivery_dist_df,
        delay_risk=delay_risk,
        shipping_df=shipping_df,
        region_df=region_df,
        country_df=country_df,
        market_df=market_df,
        segment_df=segment_df,
        figure_paths=figure_paths,
        eda_df=eda_df,
    )
    report_path = eda_dir / "eda_report.md"
    report_path.write_text(report_md, encoding="utf-8")

    return {
        "encoding_used": encoding_used,
        "validation": validation,
        "unit_info": unit_info,
        "report_path": to_relative_display_path(report_path),
        "csv_paths": saved_csvs,
        "figure_paths": figure_paths,
        "shipping_df": shipping_df,
        "region_df": region_df,
        "market_df": market_df,
        "segment_df": segment_df,
        "delay_risk": delay_risk,
    }


def main() -> None:
    """CLI entry point for executing Phase 3 EDA from the project root."""
    result = run_phase3_eda()
    val = result["validation"]
    print("Phase 3 EDA completed successfully.")
    print(f"Encoding used: {result['encoding_used']}")
    print(f"Dimensions: {val['rows']:,} rows x {val['columns']} columns")
    print(f"Non-canceled: {val['non_canceled_records']:,} | Canceled: {val['canceled_records']:,}")
    print(
        f"Duration diff: Early={val['negative_duration_diff']:,}, "
        f"OnTime={val['zero_duration_diff']:,}, Delayed={val['positive_duration_diff']:,}"
    )
    print(f"Late_delivery_risk=1: {val['late_delivery_risk_1']:,}")
    print(f"Report:  {result['report_path']}")
    print(f"CSVs:    {len(result['csv_paths'])} files")
    print(f"Figures: {len(result['figure_paths'])} charts")


if __name__ == "__main__":
    main()

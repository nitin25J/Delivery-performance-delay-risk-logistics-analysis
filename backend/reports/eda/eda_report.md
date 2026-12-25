# Phase 3 — Exploratory Data Analysis (EDA) Report

**Project:** Delivery Performance, Delay Risk, and Logistics Efficiency Analysis in Global Supply Chain Operations  
**Developer:** Nitin  
**Dataset Analyzed:** `dataset/processed/cleaned_logistics.csv` (raw file `dataset/raw/APL_Logistics.csv` untouched)  
**Unit of Analysis:** Records / delivery records (no verified Shipment ID or Order ID exists)

---

## 1. Project Objectives

This Phase 3 exploratory analysis establishes a reproducible, evidence-based baseline for understanding:
- Overall delivery-duration distributions and delay-gap characteristics.
- Canceled-record separation and source-supplied `Late_delivery_risk` consistency.
- Record-level delivery performance differences across `Shipping Mode`, `Order Region`, `Order Country`, `Market`, and `Customer Segment`.
- Data anomalies and structural limitations that must inform downstream analytics.

## 2. EDA Methodology

- Loaded `dataset/processed/cleaned_logistics.csv` using `backend.src.data_loader.load_data_with_metadata` with `dtype={"Customer Zipcode": "string"}` to preserve leading zeros.
- Dynamically recalculated every baseline metric, percentage, and summary statistic directly from the dataset (no hard-coded analytical figures).
- Defined duration difference as `Days for shipping (real) - Days for shipment (scheduled)`:
  - `< 0` → **Early**
  - `= 0` → **On Time** (by duration)
  - `> 0` → **Delayed**
- Identified canceled records via `Delivery Status == "Shipping canceled"` and separated them from non-canceled record-level analysis, documenting explicit denominators beside every percentage.
- Analyzed `Late_delivery_risk` separately from duration-based classification without overwriting the source field.
- Excluded all customer names, street addresses, ZIP codes, and customer IDs from exported reports and charts.

## 3. Dataset Dimensions

- **Rows:** `180,519` records
- **Columns:** `45`
- **Non-canceled records:** `172,765` (`95.70%` of all records)
- **Canceled records:** `7,754` (`4.30%` of all records)
- **Missing cells:** `0`
- **Customer Zipcode dtype:** `string` (length distribution: `{5: 180519}`)

## 4. Unit-of-Observation Findings

- **No verified `Shipment ID`, `Order ID`, or `Order Item ID` exists** in the 45 columns.
- Identifier columns found:

| column | nunique | is_unique_per_row | recognized_identifier_type | mean_records_per_id | max_records_per_id |
| --- | --- | --- | --- | --- | --- |
| Category Id | 51 | False | none | 3539.59 | 24551 |
| Customer Id | 20652 | False | none | 8.74 | 47 |
| Department Id | 11 | False | none | 16410.82 | 66861 |
| Order Customer Id | 20652 | False | none | 8.74 | 47 |

- `Customer Id` and `Order Customer Id` repeat across records (mean `8.74` records per customer ID, max `47`). Neither identifies a physical shipment or order.
- **Implication:** All counts and percentages in this report represent **record-level delivery indicators**, not verified unique shipment counts or shipment-level SLA compliance.

## 5. Data Validation Results

| Check | Computed Value |
| --- | --- |
| Total records | 180,519 |
| Total columns | 45 |
| Canceled records (`Delivery Status == 'Shipping canceled'`) | 7,754 |
| `Late_delivery_risk == 1` | 98,977 |
| `Late_delivery_risk == 0` | 81,542 |
| Negative duration difference (Early) | 43,366 |
| Zero duration difference (On Time by duration) | 33,753 |
| Positive duration difference (Delayed) | 103,400 |
| Missing cells total | 0 |
| Date-like columns matching keywords | `[]` (durations only; no usable date column) |

## 6. Overall Delivery-Duration Distribution

### Duration Classification by Scope

| scope | category | record_count | denominator | percentage |
| --- | --- | --- | --- | --- |
| All Records | Early | 43366 | 180519 | 24.02 |
| All Records | On Time | 33753 | 180519 | 18.7 |
| All Records | Delayed | 103400 | 180519 | 57.28 |
| Non-Canceled Records | Early | 41592 | 172765 | 24.07 |
| Non-Canceled Records | On Time | 32196 | 172765 | 18.64 |
| Non-Canceled Records | Delayed | 98977 | 172765 | 57.29 |
| Canceled Records | Early | 1774 | 7754 | 22.88 |
| Canceled Records | On Time | 1557 | 7754 | 20.08 |
| Canceled Records | Delayed | 4423 | 7754 | 57.04 |

### Delivery Status Distribution (All Records)

| category | record_count | denominator | percentage |
| --- | --- | --- | --- |
| Advance shipping | 41592 | 180519 | 23.04 |
| Shipping on time | 32196 | 180519 | 17.84 |
| Late delivery | 98977 | 180519 | 54.83 |
| Shipping canceled | 7754 | 180519 | 4.3 |

### Non-Canceled `Order Status` Distribution (`COMPLETE` vs Other Statuses)

| category | record_count | denominator | percentage |
| --- | --- | --- | --- |
| CLOSED | 19616 | 172765 | 11.35 |
| COMPLETE | 59491 | 172765 | 34.43 |
| ON_HOLD | 9804 | 172765 | 5.67 |
| PAYMENT_REVIEW | 1893 | 172765 | 1.1 |
| PENDING | 20227 | 172765 | 11.71 |
| PENDING_PAYMENT | 39832 | 172765 | 23.06 |
| PROCESSING | 21902 | 172765 | 12.68 |

- Only `COMPLETE` (`59,491` / `172,765`, `34.43%`) carries the `COMPLETE` order status. The remaining `113,274` non-canceled records (`65.57%`) hold intermediate or other statuses (`CLOSED`, `ON_HOLD`, `PAYMENT_REVIEW`, `PENDING`, `PENDING_PAYMENT`, `PROCESSING`); therefore this report refers to **non-canceled record-level analysis** rather than completed deliveries.

### Duration Summary Statistics (Days)

| scope | metric | count | mean | median | std | min | q25 | q75 | max |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| All Records | Days for shipping (real) | 180519 | 3.4977 | 3.0 | 1.6237 | 0.0 | 2.0 | 5.0 | 6.0 |
| All Records | Days for shipment (scheduled) | 180519 | 2.9318 | 4.0 | 1.3744 | 0.0 | 2.0 | 4.0 | 4.0 |
| All Records | duration_diff (real - scheduled) | 180519 | 0.5658 | 1.0 | 1.491 | -2.0 | 0.0 | 1.0 | 4.0 |
| All Records | positive_delay_days (duration_diff > 0) | 103400 | 1.6167 | 1.0 | 0.882 | 1.0 | 1.0 | 2.0 | 4.0 |
| Non-Canceled Records | Days for shipping (real) | 172765 | 3.4986 | 3.0 | 1.6234 | 0.0 | 2.0 | 5.0 | 6.0 |
| Non-Canceled Records | Days for shipment (scheduled) | 172765 | 2.9331 | 4.0 | 1.3734 | 0.0 | 2.0 | 4.0 | 4.0 |
| Non-Canceled Records | duration_diff (real - scheduled) | 172765 | 0.5655 | 1.0 | 1.4932 | -2.0 | 0.0 | 1.0 | 4.0 |
| Non-Canceled Records | positive_delay_days (duration_diff > 0) | 98977 | 1.6182 | 1.0 | 0.8825 | 1.0 | 1.0 | 2.0 | 4.0 |
| Canceled Records | Days for shipping (real) | 7754 | 3.4767 | 3.0 | 1.6298 | 0.0 | 2.0 | 5.0 | 6.0 |
| Canceled Records | Days for shipment (scheduled) | 7754 | 2.9039 | 4.0 | 1.3973 | 0.0 | 2.0 | 4.0 | 4.0 |
| Canceled Records | duration_diff (real - scheduled) | 7754 | 0.5727 | 1.0 | 1.4394 | -2.0 | 0.0 | 1.0 | 4.0 |
| Canceled Records | positive_delay_days (duration_diff > 0) | 4423 | 1.5844 | 1.0 | 0.8704 | 1.0 | 1.0 | 2.0 | 4.0 |

- **Non-canceled average duration difference (all non-canceled):** `0.5655` days (median `1.0` days).
- **Non-canceled average positive delay (delayed records only, `n=98,977`):** `1.6182` days (median `1.0` days, max `4.0` days).

## 7. Delay-Risk Analysis (`Late_delivery_risk`)

- Across **All Records** (`n=180,519`): `Late_delivery_risk = 1` accounts for `98,977` (`54.83%`) and `0` accounts for `81,542` (`45.17%`).
- Across **Non-Canceled Records** (`n=172,765`): `Late_delivery_risk = 1` agrees **100%** with `duration_diff > 0` (`0` disagreements).
- Across **Canceled Records** (`n=7,754`): **all** canceled records have `Late_delivery_risk = 0`, including `4,423` records (`57.04%` of canceled records) where `Days for shipping (real) > Days for shipment (scheduled)`.

### Cross-Tabulation — Non-Canceled Records (`Late_delivery_risk` vs Duration Class)

| Late_delivery_risk | Early | On Time | Delayed |
| --- | --- | --- | --- |
| 0 | 41592 | 32196 | 0 |
| 1 | 0 | 0 | 98977 |

### Cross-Tabulation — Canceled Records (`Late_delivery_risk` vs Duration Class)

| Late_delivery_risk | Early | On Time | Delayed |
| --- | --- | --- | --- |
| 0 | 1774 | 1557 | 4423 |
| 1 | 0 | 0 | 0 |

## 8. Shipping Mode Comparisons

| Shipping Mode | total_records | non_canceled_records | canceled_records | canceled_pct_of_total | early_pct_non_canceled | on_time_pct_non_canceled | delayed_pct_non_canceled | avg_actual_days_non_canceled | avg_scheduled_days_non_canceled | mean_duration_diff_non_canceled | avg_positive_delay_non_canceled |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Same Day | 9737 | 9293 | 444 | 4.56 | 0.0 | 52.07 | 47.93 | 0.479 | 0.0 | 0.479 | 1.0 |
| First Class | 27814 | 26513 | 1301 | 4.68 | 0.0 | 0.0 | 100.0 | 2.0 | 1.0 | 1.0 | 1.0 |
| Second Class | 35216 | 33806 | 1410 | 4.0 | 0.0 | 20.17 | 79.83 | 3.993 | 2.0 | 1.993 | 2.497 |
| Standard Class | 107752 | 103153 | 4599 | 4.27 | 40.32 | 19.91 | 39.77 | 3.994 | 4.0 | -0.006 | 1.507 |

- Highest observed record-level delay rate (non-canceled): **First Class** at `100.00%` (`26,513 / 26,513`).
- Lowest observed record-level delay rate (non-canceled): **Standard Class** at `39.77%` (`41,023 / 103,153`).
- *Note:* Observed differences reflect descriptive associations in the recorded data and do not imply that a shipping mode causes delays.

## 9. Regional Analysis (`Order Region` & `Order Country`)

### Top 5 Order Regions by Non-Canceled Delay Rate (All 23 regions saved in `regional_analysis.csv`)

| Order Region | total_records | non_canceled_records | canceled_records | delayed_non_canceled | delayed_pct_non_canceled | mean_duration_diff_non_canceled | avg_positive_delay_non_canceled |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Central Africa | 1677 | 1616 | 61 | 972 | 60.15 | 0.628 | 1.608 |
| Western Europe | 27109 | 25867 | 1242 | 15140 | 58.53 | 0.596 | 1.631 |
| South of USA | 4045 | 3855 | 190 | 2256 | 58.52 | 0.597 | 1.652 |
| South Asia | 7731 | 7455 | 276 | 4350 | 58.35 | 0.597 | 1.632 |
| East of USA | 6915 | 6617 | 298 | 3849 | 58.17 | 0.585 | 1.595 |

### Lowest 3 Order Regions by Non-Canceled Delay Rate

| Order Region | total_records | non_canceled_records | delayed_non_canceled | delayed_pct_non_canceled |
| --- | --- | --- | --- | --- |
| Caribbean | 8318 | 7951 | 4415 | 55.53 |
| West Africa | 3696 | 3571 | 1953 | 54.69 |
| Canada | 959 | 907 | 468 | 51.6 |

### Top 10 Order Countries by Non-Canceled Delay Rate *(check sample sizes before interpreting)*

| Order Country | total_records | non_canceled_records | delayed_non_canceled | delayed_pct_non_canceled |
| --- | --- | --- | --- | --- |
| Luxemburgo | 10 | 10 | 10 | 100.0 |
| Laos | 6 | 6 | 6 | 100.0 |
| Armenia | 5 | 5 | 5 | 100.0 |
| Bután | 5 | 5 | 5 | 100.0 |
| República de Gambia | 5 | 5 | 5 | 100.0 |
| Suazilandia | 5 | 5 | 5 | 100.0 |
| Sudán del Sur | 5 | 5 | 5 | 100.0 |
| Eritrea | 2 | 2 | 2 | 100.0 |
| Guinea Ecuatorial | 2 | 2 | 2 | 100.0 |
| Sáhara Occidental | 2 | 2 | 2 | 100.0 |

**Geographic Limitation:** `Latitude` and `Longitude` contain previously documented anomalies for some US/Puerto Rico customer rows and are not verified as shipment destinations. All regional analysis uses `Order Region`, `Order Country`, and `Market`; no coordinate maps were generated.

## 10. Market Analysis

| Market | total_records | non_canceled_records | canceled_records | canceled_pct_of_total | delayed_non_canceled | delayed_pct_non_canceled | mean_duration_diff_non_canceled | avg_positive_delay_non_canceled | risk_1_pct_all |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Europe | 50252 | 48090 | 2162 | 4.3 | 27743 | 57.69 | 0.569 | 1.618 | 55.21 |
| USCA | 25799 | 24627 | 1172 | 4.54 | 14138 | 57.41 | 0.575 | 1.62 | 54.8 |
| Pacific Asia | 41260 | 39585 | 1675 | 4.06 | 22712 | 57.38 | 0.569 | 1.622 | 55.05 |
| LATAM | 51594 | 49309 | 2285 | 4.43 | 28044 | 56.87 | 0.554 | 1.618 | 54.36 |
| Africa | 11614 | 11154 | 460 | 3.96 | 6340 | 56.84 | 0.562 | 1.605 | 54.59 |

- Highest observed market delay rate (non-canceled): **Europe** (`57.69%`, `n=48,090`).
- Lowest observed market delay rate (non-canceled): **Africa** (`56.84%`, `n=11,154`).

## 11. Customer Segment Analysis

| Customer Segment | total_records | non_canceled_records | canceled_records | early_pct_non_canceled | on_time_pct_non_canceled | delayed_pct_non_canceled | avg_actual_days_non_canceled | avg_scheduled_days_non_canceled | mean_duration_diff_non_canceled | avg_positive_delay_non_canceled | risk_1_pct_non_canceled |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Consumer | 93504 | 89420 | 4084 | 23.92 | 18.77 | 57.31 | 3.5 | 2.935 | 0.566 | 1.613 | 57.31 |
| Corporate | 54789 | 52528 | 2261 | 24.47 | 18.45 | 57.08 | 3.489 | 2.932 | 0.557 | 1.622 | 57.08 |
| Home Office | 32226 | 30817 | 1409 | 23.84 | 18.57 | 57.59 | 3.51 | 2.931 | 0.579 | 1.626 | 57.59 |

## 12. Canceled-Record Findings

- Total canceled records (`Delivery Status == 'Shipping canceled'`): `7,754` (`4.30%` of all records).
- Breakdown by `Order Status` within canceled records:
  - `CANCELED`: `3,692` (`47.61%` of canceled records)
  - `SUSPECTED_FRAUD`: `4,062` (`52.39%` of canceled records)
- Among canceled records, `4,423` have `duration_diff > 0` while `Late_delivery_risk = 0`.
- Canceled records are excluded from non-canceled record-level analysis and retained for transparent accounting.

## 13. Important Anomalies

- **4,423 canceled records with positive duration difference and `Late_delivery_risk = 0`:** Appears to reflect a source-rule convention that sets risk to `0` on canceled/suspected-fraud orders regardless of recorded durations.
- **Small-sample country rates:** Several countries in `Order Country` have very small `non_canceled_records`, producing extreme `0%` or `100%` observed delay rates that should not be treated as major operational bottlenecks without adequate sample volume.
- **Pre-existing Phase 2 documented anomalies:** US/PR geocoding anomalies (`105` rows `Longitude > 0`, `9` rows `Latitude < 0`), duplicate `'Electronics'` category IDs (`13` and `37`), `3` repaired shifted-address rows with `Street = 'Unknown'`, and `8` missing customer last names set to `'Unknown'` remain preserved and documented.

## 14. Dataset Limitations

- **No Shipment ID or Order ID:** Cannot confirm unique physical shipments, multi-item order bundling, or shipment-level SLA compliance.
- **No usable date or timestamp column:** No order date, ship date, or delivery date exists; seasonal trends, monthly/yearly patterns, and time-series analysis cannot be performed.
- **Unverified coordinate semantics:** `Latitude`/`Longitude` represent anomalous customer-side geocodes rather than verified destinations.
- **Source-supplied `Late_delivery_risk`:** Matches `duration_diff > 0` on 100% of non-canceled records; it is not an independent predictive model output.

## 15. Preliminary Operational Observations

### Observed Facts
- `98,977` of `172,765` non-canceled records (`57.29%`) exceed their scheduled duration.
- Record-level delay rates vary substantially across shipping modes, ranging from `39.77%` (**Standard Class**) to `100.00%` (**First Class**).
- Across the 5 markets and 3 customer segments, record-level delay rates cluster within a relatively narrow range compared with shipping-mode differences (see tables above).

### Interpretation
- The tight scheduled windows of faster shipping tiers (e.g., `First Class` scheduled at 1 day and `Second Class` at 2 days) leave less schedule buffer than `Standard Class` (4 days), which is consistent with their higher observed positive-duration rates — though causation cannot be established from descriptive fields alone.
- Because `Late_delivery_risk` aligns identically with `duration_diff > 0` on non-canceled rows and equals `0` on all canceled rows, using it blindly without separating canceled records understates recorded positive-duration cases.

### Recommendations for Next Phases
- Keep canceled records clearly filterable and separated from non-canceled record-level analysis KPIs in any upcoming interactive views.
- Pair every regional or country delay rate with record volume (`n`) and apply minimum-volume context before highlighting priority regions.
- Avoid time-series views, destination maps, and causal claims unless date columns, verified coordinates, and shipment identifiers become available.

## Generated Figures

- `backend/reports/eda/figures/01_duration_classification_distribution.png`
- `backend/reports/eda/figures/02_delivery_status_distribution.png`
- `backend/reports/eda/figures/03_late_delivery_risk_distribution.png`
- `backend/reports/eda/figures/04_duration_difference_histogram.png`
- `backend/reports/eda/figures/05_actual_vs_scheduled_duration.png`
- `backend/reports/eda/figures/06_shipping_mode_performance.png`
- `backend/reports/eda/figures/07_shipping_mode_delay_rate.png`
- `backend/reports/eda/figures/08_regional_delay_rate.png`
- `backend/reports/eda/figures/09_market_performance_comparison.png`
- `backend/reports/eda/figures/10_customer_segment_performance.png`
- `backend/reports/eda/figures/11_risk_vs_duration_heatmap.png`
- `backend/reports/eda/figures/12_canceled_vs_non_canceled.png`

# Phase 4 — KPI Validation & Reconciliation Report

**Project:** Delivery Performance, Delay Risk, and Logistics Efficiency Analysis in Global Supply Chain Operations  
**Developer:** Nitin  
**Primary Eligible Cohort (`COMPLETE` & Non-Canceled):** `59,491` records (`32.96%` of `180,519` total records)  
**Supporting Non-Canceled Reference Cohort:** `172,765` records (`95.70%`)  
**Canceled Records Excluded from Primary Cohort:** `7,754` records (`4.30%`)

## 1. Automated Baseline Verification

| Baseline Check | Computed Value |
| --- | --- |
| Total records | 180,519 |
| Total columns | 45 |
| Non-canceled records | 172,765 |
| Canceled records | 7,754 |
| `Late_delivery_risk == 1` (all records) | 98,977 |
| Early (`duration_diff < 0`, all records) | 43,366 |
| On Time (`duration_diff == 0`, all records) | 33,753 |
| Delayed (`duration_diff > 0`, all records) | 103,400 |
| `Customer Zipcode` dtype | `string` |
| Invalid/non-finite duration rows excluded | 0 |

## 2. Cohort Reconciliation (`Order Status` × `Delivery Status`)

| order_status | delivery_status | record_count | primary_eligible_record_count | invalid_duration_excluded_count | pct_of_all_records | cohort_classification | included_in_primary_kpi_cohort |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CANCELED | Shipping canceled | 3692 | 0 | 0 | 2.0452 | Excluded: Canceled | False |
| CLOSED | Advance shipping | 4809 | 0 | 0 | 2.664 | Excluded: Non-COMPLETE Non-Canceled | False |
| CLOSED | Shipping on time | 3698 | 0 | 0 | 2.0485 | Excluded: Non-COMPLETE Non-Canceled | False |
| CLOSED | Late delivery | 11109 | 0 | 0 | 6.1539 | Excluded: Non-COMPLETE Non-Canceled | False |
| COMPLETE | Advance shipping | 14136 | 14136 | 0 | 7.8308 | Primary Eligible (COMPLETE & Non-Canceled) | True |
| COMPLETE | Shipping on time | 11156 | 11156 | 0 | 6.18 | Primary Eligible (COMPLETE & Non-Canceled) | True |
| COMPLETE | Late delivery | 34199 | 34199 | 0 | 18.9448 | Primary Eligible (COMPLETE & Non-Canceled) | True |
| ON_HOLD | Advance shipping | 2413 | 0 | 0 | 1.3367 | Excluded: Non-COMPLETE Non-Canceled | False |
| ON_HOLD | Shipping on time | 1941 | 0 | 0 | 1.0752 | Excluded: Non-COMPLETE Non-Canceled | False |
| ON_HOLD | Late delivery | 5450 | 0 | 0 | 3.0191 | Excluded: Non-COMPLETE Non-Canceled | False |
| PAYMENT_REVIEW | Advance shipping | 420 | 0 | 0 | 0.2327 | Excluded: Non-COMPLETE Non-Canceled | False |
| PAYMENT_REVIEW | Shipping on time | 391 | 0 | 0 | 0.2166 | Excluded: Non-COMPLETE Non-Canceled | False |
| PAYMENT_REVIEW | Late delivery | 1082 | 0 | 0 | 0.5994 | Excluded: Non-COMPLETE Non-Canceled | False |
| PENDING | Advance shipping | 4857 | 0 | 0 | 2.6906 | Excluded: Non-COMPLETE Non-Canceled | False |
| PENDING | Shipping on time | 3658 | 0 | 0 | 2.0264 | Excluded: Non-COMPLETE Non-Canceled | False |
| PENDING | Late delivery | 11712 | 0 | 0 | 6.488 | Excluded: Non-COMPLETE Non-Canceled | False |
| PENDING_PAYMENT | Advance shipping | 9588 | 0 | 0 | 5.3114 | Excluded: Non-COMPLETE Non-Canceled | False |
| PENDING_PAYMENT | Shipping on time | 7322 | 0 | 0 | 4.0561 | Excluded: Non-COMPLETE Non-Canceled | False |
| PENDING_PAYMENT | Late delivery | 22922 | 0 | 0 | 12.6978 | Excluded: Non-COMPLETE Non-Canceled | False |
| PROCESSING | Advance shipping | 5369 | 0 | 0 | 2.9742 | Excluded: Non-COMPLETE Non-Canceled | False |
| PROCESSING | Shipping on time | 4030 | 0 | 0 | 2.2325 | Excluded: Non-COMPLETE Non-Canceled | False |
| PROCESSING | Late delivery | 12503 | 0 | 0 | 6.9261 | Excluded: Non-COMPLETE Non-Canceled | False |
| SUSPECTED_FRAUD | Shipping canceled | 4062 | 0 | 0 | 2.2502 | Excluded: Canceled | False |

## 3. Denominator & Sum Reconciliation Checks

| check | expected | actual | status |
| --- | --- | --- | --- |
| No canceled records in primary eligible cohort | 0 | 0 | PASS |
| All primary eligible records have Order Status == COMPLETE | 59491 | 59491 | PASS |
| Early + On-Time Exact + Delayed == Eligible Records | 59491 | 59491 | PASS |
| Reconciliation table sum == Total Dataset Records | 180519 | 180519 | PASS |
| Reconciliation primary_eligible_record_count sum == Eligible Cohort | 59491 | 59491 | PASS |
| Reconciliation invalid_duration_excluded_count sum == Invalid Duration Rows | 0 | 0 | PASS |
| Primary eligible + Non-COMPLETE NC + Canceled == Total | 180519 | 180519 | PASS |
| Group sum matches eligible cohort (shipping_mode) | 59491 | 59491 | PASS |
| Group delayed sum matches primary delayed (shipping_mode) | 34199 | 34199 | PASS |
| Group sum matches eligible cohort (regional) | 59491 | 59491 | PASS |
| Group delayed sum matches primary delayed (regional) | 34199 | 34199 | PASS |
| Group sum matches eligible cohort (market) | 59491 | 59491 | PASS |
| Group delayed sum matches primary delayed (market) | 34199 | 34199 | PASS |
| Group sum matches eligible cohort (customer_segment) | 59491 | 59491 | PASS |
| Group delayed sum matches primary delayed (customer_segment) | 34199 | 34199 | PASS |

## 4. `Late_delivery_risk` Consistency Check (Primary Cohort)

- `Late_delivery_risk == 1` count: `34,199 / 59,491` (`57.4860%`)
- `duration_diff > 0` count: `34,199 / 59,491` (`57.4860%`)
- Agreements: `59,491` | Disagreements: `0`
- Identical to duration-based delayed indicator: **`True`**
- Interpretation: Source-supplied `Late_delivery_risk` is redundant with `duration_diff > 0` inside this eligible cohort and must **not** be treated as an independent prediction or future delay probability.

## 5. Primary KPI Snapshot

| kpi_id | kpi_name | cohort_scope | metric_type | value | unit | numerator | denominator | notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| KPI-1 | On-Time Delivery Rate (Early + Exact On Time) | Primary Eligible (COMPLETE & Non-Canceled) | primary | 42.514 | % | 25292 | 59491 | Record-level; early (duration_diff < 0) + exact on-time (duration_diff == 0). |
| KPI-1a | Early Record Rate | Primary Eligible (COMPLETE & Non-Canceled) | breakdown | 23.7616 | % | 14136 | 59491 | duration_diff < 0. |
| KPI-1b | Exact On-Time Duration Rate | Primary Eligible (COMPLETE & Non-Canceled) | breakdown | 18.7524 | % | 11156 | 59491 | duration_diff == 0. |
| KPI-1c | Delayed Record Rate | Primary Eligible (COMPLETE & Non-Canceled) | breakdown | 57.486 | % | 34199 | 59491 | duration_diff > 0. |
| KPI-2 | Average Delivery Delay (Positive Only) | Primary Eligible (COMPLETE & Non-Canceled) | primary | 1.5969 | days | 54614.0 | 34199 | Mean(duration_diff) among delayed eligible records only (duration_diff > 0). |
| KPI-2a | Median Positive Delay | Primary Eligible (COMPLETE & Non-Canceled) | breakdown | 1.0 | days |  | 34199 | Delayed eligible records only. |
| KPI-2b | Maximum Positive Delay | Primary Eligible (COMPLETE & Non-Canceled) | breakdown | 4.0 | days |  | 34199 | Global normalizer used for KPI-4. |
| KPI-2c | Overall Mean Signed Duration Difference | Primary Eligible (COMPLETE & Non-Canceled) | breakdown | 0.5623 | days |  | 59491 | Includes negative (early), zero, and positive differences. |
| KPI-3 | Late Delivery Risk Ratio (Source Flag) | Primary Eligible (COMPLETE & Non-Canceled) | primary | 57.486 | % | 34199 | 59491 | Source-supplied flag; disagreements with duration_diff > 0: 0. Not an independent prediction. |
| KPI-4 | Shipping Mode Efficiency Index (Range) | Primary Eligible (COMPLETE & Non-Canceled) | project_defined_index | 51.3213 to 88.1163 | index (0-100) |  |  | Project-defined comparative index computed separately per mode using eligible_records_mode × global_max_positive_delay_days; see shipping_mode_kpis.csv for mode-specific counts and denominators. |
| KPI-5 | Regional Delay Index (Range) | Primary Eligible (COMPLETE & Non-Canceled) | project_defined_index | 94.3260 to 106.1378 | index (100=cohort avg) |  | 59491 | Project-defined comparative index showing the range across regional values benchmarked against the overall primary eligible cohort delay rate (100 = cohort avg); see regional_kpis.csv for region-specific counts, denominators, and sample-size flags. |
| REF-1 | On-Time Delivery Rate (Early + Exact On Time) | Non-Canceled Records (Reference) | reference | 42.71 | % | 73788 | 172765 | Phase 3 reconciliation reference; includes non-COMPLETE non-canceled statuses. |
| REF-2 | Average Delivery Delay (Positive Only) | Non-Canceled Records (Reference) | reference | 1.6182 | days | 160163.0 | 98977 | Phase 3 reconciliation reference. |
| REF-3 | Late Delivery Risk Ratio (Source Flag) | Non-Canceled Records (Reference) | reference | 57.29 | % | 98977 | 172765 | Phase 3 reconciliation reference; disagreements: 0. |

## 6. Low-Volume Group Flags

- Configured minimum eligible-record threshold: **`30`**
- Low-volume `Order Region` groups (`eligible_records < 30`): **`0`**

## 7. Known Limitations

- Record-level metrics only; no verified unique `Shipment ID`, `Order ID`, or `Order Item ID` exists.
- No usable order/shipping/delivery date columns exist (no time-series KPIs).
- `Latitude`/`Longitude` are excluded from regional analytics due to previously documented US/PR geocoding anomalies.
- KPI-4 (Shipping Mode Efficiency Index) and KPI-5 (Regional Delay Index) are project-defined comparative indices.
- Overall global maximum positive delay in primary eligible cohort: **`4.0` days**.

# Phase 4 — KPI Definitions & Methodology

**Project:** Delivery Performance, Delay Risk, and Logistics Efficiency Analysis in Global Supply Chain Operations  
**Developer:** Nitin  
**Input Dataset:** `dataset/processed/cleaned_logistics.csv` (read with `dtype={"Customer Zipcode": "string"}`)

## Cohort Definitions & Unit of Observation

- **Unit of Observation:** All metrics are **record-level indicators**, not verified unique shipment or order counts, because no verified `Shipment ID`, `Order ID`, or `Order Item ID` exists in this dataset.
- **Primary KPI Cohort (`eligible_completed_records`):** `Order Status == "COMPLETE"` **AND** `Delivery Status != "Shipping canceled"`, with finite numeric `Days for shipping (real)` and `Days for shipment (scheduled)`. `CLOSED` and other intermediate statuses are **excluded** from the primary cohort.
- **Supporting Comparison Cohort (`Non-Canceled Records`):** All rows with `Delivery Status != "Shipping canceled"`. Reported separately for reconciliation with Phase 3 and never mixed into primary KPI denominators.
- **Canceled Records (`Delivery Status == "Shipping canceled"`):** Excluded from primary KPIs and reported separately (cancellation % always uses **all records** of the corresponding group as denominator).
- **Duration Difference:** `duration_diff = Days for shipping (real) - Days for shipment (scheduled)` (`< 0`: Early, `= 0`: Exact On Time, `> 0`: Delayed).

---

## KPI 1 — On-Time Delivery Rate (%)

- **Type:** Standard descriptive record-level delivery indicator (adapted to COMPLETE-status cohort).
- **Business Purpose:** Measures the share of primary eligible records delivered on or before the scheduled shipping duration.
- **Formula:** `(Count(duration_diff <= 0) / Total Eligible Records) × 100`
- **Numerator:** Eligible records with `duration_diff < 0` (Early) **plus** `duration_diff == 0` (Exact On Time).
- **Denominator:** Total primary eligible records (`COMPLETE` and non-canceled).
- **Treatment of Early / Delayed / Canceled:** Early counted as meeting schedule; Delayed (`duration_diff > 0`) excluded from numerator (retained in denominator); Canceled excluded from both.
- **Grouping Dimensions:** Overall, Shipping Mode, Order Region, Market, Customer Segment.
- **Known Limitations:** Record-level only; excludes non-COMPLETE statuses (`CLOSED`, `PENDING`, `PROCESSING`, etc.); no calendar date/SLA timestamps exist.

## KPI 2 — Average Delivery Delay (Days)

- **Type:** Standard descriptive duration metric (positive delay subset).
- **Business Purpose:** Quantifies the average magnitude of schedule overrun among records that actually exceeded their scheduled duration.
- **Formula:** `Mean(duration_diff)` across eligible records where `duration_diff > 0`.
- **Numerator:** Sum of positive `duration_diff` values (`duration_diff > 0`) in eligible cohort.
- **Denominator:** Count of delayed eligible records (`duration_diff > 0`).
- **Treatment of Early / Delayed / Canceled:** Early and Exact On-Time records are excluded from this positive-delay average (a separate `overall_mean_signed_duration_diff_days` is provided across all eligible records); Canceled excluded.
- **Grouping Dimensions:** Overall, Shipping Mode, Order Region, Market, Customer Segment.
- **Known Limitations:** Discrete integer day values (`1` to `4` days in this dataset) hide intra-day variance.

## KPI 3 — Late Delivery Risk Ratio (%)

- **Type:** Source-supplied binary flag ratio (**not** an independent prediction or future delay probability).
- **Business Purpose:** Tracks the percentage of primary eligible records flagged `Late_delivery_risk == 1` in the source dataset and audits agreement with `duration_diff > 0`.
- **Formula:** `(Count(Late_delivery_risk == 1) / Total Eligible Records) × 100`
- **Numerator:** Eligible records with `Late_delivery_risk == 1`.
- **Denominator:** Total primary eligible records.
- **Treatment of Early / Delayed / Canceled:** Canceled excluded from primary cohort (note: Phase 2/3 showed all canceled records carry `Late_delivery_risk == 0`, including `4,423` with `duration_diff > 0`).
- **Grouping Dimensions:** Overall primary eligible cohort (`COMPLETE` & non-canceled) and supporting overall non-canceled reference cohort only. Separate grouped source-risk-ratio columns are not generated; grouped tables report duration-based delayed rates because the source risk flag is redundant with duration-based delay in the verified non-canceled dataset.
- **Known Limitations:** Redundant with duration-based delay rate inside non-canceled cohorts (`0` disagreements verified); must **not** be interpreted as a predictive model score or probability.

## KPI 4 — Shipping Mode Efficiency Index

- **Type:** **Project-defined comparative index** (not an externally standardized industry metric).
- **Business Purpose:** Ranks shipping modes on a `0–100` scale reflecting normalized positive-delay burden per eligible record (higher = lower normalized positive-delay burden).
- **Formula:** `100 × (1 − Total Positive Delay Days_mode / (Eligible Records_mode × Global Max Positive Delay Days))`
  where `Total Positive Delay Days_mode = Sum(max(duration_diff, 0))` for eligible records in that mode, and `Global Max Positive Delay Days` is computed dynamically from the primary eligible cohort.
- **Edge-Case Convention:** Empty mode → undefined (`None`/`NaN`). If no positive delay exists in the entire primary cohort (`global_max == 0`), index is defined as `100.0` (`NO_POSITIVE_DELAY_BASELINE`).
- **Treatment of Early / Delayed / Canceled:** Early records contribute `0` positive delay days (reducing delay burden per eligible record); Delayed records contribute their positive `duration_diff`; Canceled records excluded (reported separately as `canceled_pct_of_all_mode_records` using **all records** in the mode).
- **Grouping Dimensions:** `Shipping Mode`.
- **Known Limitations:** Sensitive to the common maximum positive-delay normalizer; descriptive only (does not imply causation).

## KPI 5 — Regional Delay Index

- **Type:** **Project-defined comparative index** (not an externally standardized industry metric).
- **Business Purpose:** Benchmarks each region's (and supporting market/segment's) delayed-record rate against the overall primary eligible cohort (`100` = cohort average; `>100` = higher delay rate; `<100` = lower delay rate).
- **Formula:** `(Group Delayed Record Rate / Overall Primary Cohort Delayed Rate) × 100`
- **Numerator:** Group delayed eligible records / group eligible records (`× 100`).
- **Denominator:** Overall primary eligible delayed records / overall primary eligible records (`× 100`).
- **Sample-Size Flagging:** Groups with fewer than `30` eligible records are retained (never dropped) and flagged `LOW_VOLUME`.
- **Edge-Case Convention:** If overall delayed rate is `0` or a group has `0` eligible records, index is left undefined (`None`/`NaN`) instead of dividing by zero.
- **Treatment of Early / Delayed / Canceled:** Early and On Time are in the group denominator; Delayed in both numerator and denominator; Canceled excluded.
- **Grouping Dimensions:** `Order Region` (primary), plus supporting `Market` and `Customer Segment` tables.
- **Known Limitations:** Does not use `Latitude`/`Longitude` due to previously documented US/PR geocoding anomalies; small-volume groups may show unstable index values.

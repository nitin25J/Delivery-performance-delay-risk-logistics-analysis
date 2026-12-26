# Delivery Performance, Delay Risk, and Logistics Efficiency Analysis in Global Supply Chain Operations

---

## 1. Title Page

**Project Title:** Delivery Performance, Delay Risk, and Logistics Efficiency Analysis in Global Supply Chain Operations

**Project Phase:** Phase 8 — Final Research Paper (Project Synthesis, Methodology, Empirical Findings, System Architecture, and Validation)

**Developer / Author:** Nitin

**Internship Context:** Unified Mentor — APL Logistics (KWE Group) *(context only; see Section 7 for verified dataset provenance)*

**Technology Stack:** Python (`3.14.0` local; Streamlit Community Cloud deployment configured using Python), Pandas (`3.0.1`), NumPy (`2.4.3`), Plotly (`7.1.0`), Matplotlib (`3.10.8`), Seaborn (`0.13.2`), Streamlit (`1.67.0`), pytest (`9.1.1`)

**Source Code Repository:** https://github.com/nitin25J/Delivery-performance-delay-risk-logistics-analysis

**Live Deployed Dashboard:** https://delivery-logistics-dashboard.streamlit.app/

**Public Minimized Dataset:** https://huggingface.co/datasets/Nitin25j/delivery-performance-logistics-public-data

**Verified Repository Baseline:** Branch `main` | Commit `4edcd9c4b54d5643e35122e2d0f2c88cc5f1331c`

**Date:** December 26, 2026

> **Author & Institutional Disclosure:** Only verified project attributes are recorded on this title page. No institutional approvals, academic supervisor assignments, degree affiliations, or corporate endorsements are claimed beyond the verified internship project context stated above.

> **Provenance Notice:** Although this project was completed within the Unified Mentor — APL Logistics (KWE Group) internship context, the underlying analytical data is **not** operational data collected by APL Logistics. Independent cryptographic verification (Section 7) established that the source dataset is a subsetted, re-ordered, and rounded derivative of the publicly licensed *DataCo SMART SUPPLY CHAIN FOR BIG DATA ANALYSIS* dataset (Constante, Silva, & Pereira, 2019), distributed under the Creative Commons Attribution 4.0 International (CC BY 4.0) license.

---

## 2. Abstract

Global supply chain competitiveness depends heavily on reliable order fulfillment, predictable transit windows, and transparent monitoring of delivery delays. This project presents an end-to-end, reproducible logistics analytics platform developed in Python and deployed via Streamlit Community Cloud to evaluate record-level delivery performance, schedule-overrun severity, cancellation exposure, shipping-mode efficiency, regional delay patterns, and customer-segment variation across `180,519` supply chain records derived from the public DataCo research dataset (Constante et al., 2019).

A modular eight-phase engineering workflow separates data ingestion, deterministic cleaning, exploratory data analysis (EDA), a reusable Key Performance Indicator (KPI) engine, an interactive dashboard comprising an executive landing page and five analytical pages supporting Light Mode and Dark Mode, automated regression testing, cloud deployment using a privacy-minimized public dataset (with identified customer fields removed), and formal documentation. Rigorous cohort separation distinguishes the primary eligible `COMPLETE` non-canceled cohort (`59,491` records; `32.96%` of total records) from the broader non-canceled reference cohort (`172,765` records; `95.70%`) and canceled records (`7,754` records; `4.30%`). Within the primary eligible cohort, the record-level **On-Time Delivery Rate (KPI-1)** is **`42.5140%`** (`25,292 / 59,491`, comprising `23.7616%` early and `18.7524%` exact on-time records), while **`57.4860%`** (`34,199 / 59,491`) exceed scheduled shipping duration. Among delayed eligible records, **Average Positive Delivery Delay (KPI-2)** is **`1.5969` days** (median `1.0` day, maximum `4.0` days; overall signed mean duration difference `0.5623` days). The source-supplied **Late Delivery Risk Ratio (KPI-3)** equals **`57.4860%`** with `0` disagreements against positive duration difference inside non-canceled cohorts, demonstrating that it is a deterministic indicator rather than an independent predictive model. Two project-defined descriptive indices quantify comparative performance: the **Shipping Mode Efficiency Index (KPI-4)** ranges from **`51.3213`** (*Second Class*) to **`88.1163`** (*Same Day*), while **First Class** records a `100.00%` delayed rate under its 1-day scheduled window; the **Regional Delay Index (KPI-5)** ranges from **`94.3260`** (*West Africa*) to **`106.1378`** (*South of USA*) relative to the cohort average benchmark (`100.0`). Across the five markets and three customer segments, record-level delay rates cluster tightly (`55.50%–59.01%` and `57.14%–57.66%`, respectively).

All analytical calculations, data-quality checks, privacy guardrails, dashboard pages, and theme persistence behaviors are backed by `78` passing automated pytest checks (`0` failures). The main contribution is a transparent, reproducible, privacy-conscious, and deployable supply chain analytics framework that pairs strict data-integrity auditing with honest methodological disclosure regarding unit-of-observation, temporal, geographic, and provenance constraints.

---

## 3. Keywords

Supply Chain Analytics; Delivery Performance; Logistics Efficiency; Delivery Delays; KPI Analysis; Exploratory Data Analysis; Data Quality Engineering; Streamlit Dashboard; Interactive Visualization; Reproducible Analytics; Open Research Data.

---

## 4. Introduction

Modern supply chains operate as interconnected, multi-tier distribution networks in which customer satisfaction and operational competitiveness depend on executing physical deliveries within promised lead times (Christopher, 2016). Unlike isolated manufacturing or warehousing functions, outbound delivery performance directly influences customer trust, downstream inventory planning, fulfillment cost exposure, and service-level reputation. When actual transit times repeatedly exceed scheduled commitments, organizations experience compounding operational consequences: elevated customer inquiries, emergency expediting costs, disrupted retail or partner schedules, buffer-stock inflation, and higher order-cancellation or fraud-review exposure (Gunasekaran, Patel, & McGaughey, 2004).

Evaluating delivery reliability across global markets requires more than a single headline average. Aggregate delay percentages conceal critical heterogeneity across **shipping tiers** (where tighter scheduled windows dramatically alter delay exposure), **geographical regions** (where low-volume markets can distort naive rankings), **order lifecycle statuses** (where mixing canceled, pending, or fraud-flagged orders into delivery KPIs biases performance reporting), and **customer segments**. Structured performance measurement frameworks emphasize clear metric definitions, explicit denominators, and decision-oriented indicators aligned with operational strategy (Beamon, 1999; Shepherd & Günter, 2006).

In practice, however, logistics reporting frequently relies on static spreadsheets, inconsistent cohort filters, unverified risk flags, and dashboards that conflate descriptive indicators with predictive analytics. To address these shortcomings within an industry-style analytics workflow, this project builds a modular Python analytics platform—spanning deterministic data cleaning, exploratory profiling, transparent KPI computation, automated regression testing, privacy-minimized public dataset hosting (with identified customer fields removed), and an interactive Streamlit application comprising an executive landing page and five analytical pages—designed to communicate actual empirical patterns accurately while explicitly documenting data limitations.

---

## 5. Problem Statement

Conventional operational reporting in supply chain environments commonly encounters five interconnected analytical challenges:

1. **Prevalence and Severity of Delivery Delays:** Distinguishing *how often* deliveries miss scheduled duration from *how severely* delayed records overrun their schedule requires separating delay frequency (percentage delayed) from conditional positive-delay magnitude (mean days late among delayed records only), rather than relying on a single signed mean that lets early arrivals mask late deliveries.
2. **Scheduled vs. Actual Shipping Duration Discrepancies:** Comparing realized transit days against scheduled days across service tiers exposes structural gaps between service commitments and observed execution, particularly when faster tiers operate with zero- or one-day buffers.
3. **Shipping-Mode Performance Trade-offs:** A shipping mode with a moderate delay rate but severe multi-day overruns (e.g., `2–4` days late) imposes a different cumulative delay burden than a mode whose delays are consistently bounded at `1` day. Simple delay percentages alone fail to capture that burden.
4. **Regional Bottlenecks and Small-Sample Distortion:** Across `23` global regions and `164` order countries, unadjusted delay rankings can overemphasize small-sample territories (`n = 2` to `n = 10` records) that exhibit extreme `0%` or `100%` rates purely due to sample size, while masking high-volume regional patterns.
5. **Opacity, Cohort Mixing, and Data-Quality Blind Spots:** Treating canceled or `SUSPECTED_FRAUD` records as ordinary deliveries, accepting source-supplied risk flags (`Late_delivery_risk`) uncritically as predictive probabilities, ignoring missing/shifted address fields or encoding errors, or omitting unit-of-observation audits undermines executive trust in analytics.

This project addresses these challenges through an auditable, reproducible, record-level analytical system with explicit cohort boundaries, denominator documentation, validation gates, and interactive exploration tools.

---

## 6. Project Objectives

The project established and delivered the following concrete objectives across eight structured phases:

1. **Modular Architecture (Phase 1):** Establish a clean, maintainable three-folder architecture (`frontend/`, `backend/`, `dataset/`) separating Streamlit presentation code, backend analytical modules, automated tests, aggregate reports, and gitignored local datasets.
2. **Deterministic Data Understanding & Cleaning (Phase 2):** Implement a reproducible Pandas preprocessing pipeline handling encoding fallback (`cp1252` → `UTF-8`), missing-value remediation without synthetic data fabrication, whitespace normalization, ZIP-code preservation as zero-padded strings, delivery validation flags, duplicate checks, and quality reporting—leaving the raw CSV unmodified.
3. **Exploratory Data Analysis (Phase 3):** Characterize duration-based delivery outcomes, canceled-record separation, `Late_delivery_risk` consistency, shipping-mode comparisons, regional/market/segment patterns, and unit-of-observation limitations via reproducible code, aggregate CSV summaries, and 12 static diagnostic figures.
4. **Transparent KPI Analytical Engine (Phase 4):** Build a reusable backend KPI engine (`backend/src/analytics.py`) implementing five documented KPIs—three standard descriptive metrics and two explicitly labeled project-defined comparative indices—along with `Order Status × Delivery Status` cohort reconciliation and strict non-PII export controls.
5. **Interactive Executive Dashboard (Phase 5):** Develop a Streamlit application comprising an executive landing page and five analytical pages backed directly by the Phase 4 engine with shared, persistent sidebar filters (`Market`, `Order Region`, `Shipping Mode`, `Customer Segment`), dynamic benchmark recalculation, graceful empty states, zero-delay formatting guards, and Light Mode / Dark Mode theming.
6. **Comprehensive Testing & Validation (Phase 6):** Construct an automated pytest and Streamlit `AppTest` regression suite covering raw-data checksum integrity, cleaning reproducibility, KPI parity, cross-page filter and theme persistence, edge cases, and privacy/security audits.
7. **Cloud Deployment & Public Data Governance (Phase 7):** Perform cryptographic provenance verification, produce a sanitized 10-column CC BY 4.0 derivative hosted publicly on Hugging Face Hub without authentication credentials, implement local-first / public-URL fallback loading, and deploy on Streamlit Community Cloud.
8. **Academic & Executive Synthesis (Phase 8):** Deliver this research paper and a companion non-technical executive summary grounded strictly in verified repository artifacts and peer-reviewed or official technical sources.

---

## 7. Dataset Description

### 7.1 Source, Authorship, and License

The dataset analyzed in this project is a verified derivative of the publicly available research dataset:

- **Original Dataset Title:** *DataCo SMART SUPPLY CHAIN FOR BIG DATA ANALYSIS*
- **Original Authors:** Fabian Constante, Fernando Silva, and António Pereira (Instituto Politécnico de Leiria, 2019)
- **Repository:** Mendeley Data, Version 5 (published March 12, 2019)
- **Official URL:** https://data.mendeley.com/datasets/8gx2fvg2k6/5
- **DOI:** `10.17632/8gx2fvg2k6.5`
- **License:** Creative Commons Attribution 4.0 International (**CC BY 4.0**) — https://creativecommons.org/licenses/by/4.0/ (Creative Commons, n.d.)

### 7.2 Provenance Distinction and Cryptographic Verification

During Phase 7 (`backend/reports/phase7/provenance_verification.md`), the official Mendeley Data V5 file (`DataCoSupplyChainDataset.csv`, `95,910,149` bytes, `180,519 × 53`, `cp1252`, SHA-256 `fa6d022ed437155e1a2f0378710602848703c8a7f203f7ff5d77805bf8480aa6`) was independently downloaded into an isolated directory outside the repository and compared programmatically against the local raw internship file (`dataset/raw/APL_Logistics.csv`).

| Verification Dimension | Result |
| --- | --- |
| Row count match | `180,519` (official) vs. `180,519` (local raw) — **exact match** |
| Column name & relative order match | **`40 / 40`** exact matches; `0` renamed; `0` extra |
| Row-order difference | Local raw is sorted ascending by `Customer Id` (`is_monotonic_increasing = True`) |
| Sorted 10-column public-field multiset | **`0` differing rows out of `180,519`** (both raw and whitespace-normalized) |
| Sorted 40-column row-hash multiset *(monetary floats rounded 2dp, lat/lon 6dp)* | **`0` differing row hashes out of `180,519`** |
| Phase 4 KPI parity on official V5 derivative | **Exact match** on all `7` primary reference metrics |

**Critical Provenance Distinction:** This project was conducted in the Unified Mentor — APL Logistics (KWE Group) internship context, and the local filename `APL_Logistics.csv` reflects that packaging. However, **no evidence establishes that this dataset was collected by APL Logistics**; cryptographic verification confirms it is a **subsetted, `Customer Id`-sorted, 2-decimal-rounded derivative of the public DataCo research dataset**. Redistribution is permitted under CC BY 4.0 with proper attribution, license link, and a statement of modifications, and must not imply endorsement by the original authors.

### 7.3 Dataset Representations Across the Pipeline

| Dataset Artifact | Location | Dimensions | Encoding | Size (Bytes) | SHA-256 Checksum | Git / Hosting Status |
| --- | --- | --- | --- | ---: | --- | --- |
| Official DataCo V5 *(reference verification only)* | External scratch *(not stored in repo)* | `180,519 × 53` | `cp1252` | `95,910,149` | `fa6d022ed437155e1a2f0378710602848703c8a7f203f7ff5d77805bf8480aa6` | Mendeley Data V5 |
| Local Raw Source | `dataset/raw/APL_Logistics.csv` | `180,519 × 40` | `cp1252` | `62,500,190` | `F0EB8308BBF8B80DF166CC3828B1EFB12956AC08BE0E99F71C8DDF811664F685` | Local only (gitignored) |
| Local Cleaned Dataset | `dataset/processed/cleaned_logistics.csv` | `180,519 × 45` | `utf-8` | `65,590,892` | `31C6BA2D2CC7D12F8C071B96D9C0771470AE63CDBFBDAA8E1C8ABD06D623FC59` | Local only (gitignored) |
| Public Minimized Derivative | `dataset/public/cleaned_logistics_public.csv` | `180,519 × 10` | `utf-8` | `15,882,806` | `DF9A69948ADD6F95E92DB55ED85D64ACD829DFF9261F5FDCD5ADD63919E225E5` | Hugging Face public dataset *(gitignored locally)* |

The `13` official DataCo columns absent from `dataset/raw/APL_Logistics.csv` are: `Customer Email`, `Customer Password`, `order date (DateOrders)`, `Order Id`, `Order Item Cardprod Id`, `Order Item Id`, `Order Zipcode`, `Product Card Id`, `Product Category Id`, `Product Description`, `Product Image`, `Product Status`, and `shipping date (DateOrders)`.

### 7.4 Minimization for Public Cloud Hosting & Modifications Statement

To eliminate unnecessary personal and identifying information prior to public hosting on Hugging Face Hub (`Nitin25j/delivery-performance-logistics-public-data`), `35` columns were removed from the `45`-column local cleaned dataset (`43` omitted relative to the official `53`-column DataCo V5 release):

- **Excluded (`35` from cleaned CSV):** All direct customer-identifying fields (`Customer Fname`, `Customer Lname`, `Customer Street`, `Customer City`, `Customer State`, `Customer Country`, `Customer Zipcode`), customer/catalog identifiers (`Customer Id`, `Order Customer Id`, `Category Id`, `Department Id`), unverified coordinates (`Latitude`, `Longitude`), unused financial/catalog/free-text columns (`19` fields including `Product Name`), and `5` Phase 2 helper flags recomputed dynamically at runtime.
- **Retained (`10` operational columns):** `Days for shipping (real)`, `Days for shipment (scheduled)`, `Delivery Status`, `Late_delivery_risk`, `Order Status`, `Shipping Mode`, `Order Region`, `Order Country`, `Market`, and `Customer Segment`.
- **Modifications applied:** Column omission (`43 / 53` omitted), whitespace trimming and internal-space collapsing on `Order Region`, `cp1252` → `UTF-8` conversion, and inherited `Customer Id` ascending row order. All `180,519` rows and `0` missing cells are preserved.

### 7.5 Unit-of-Observation Audit

The automated `inspect_unit_of_observation()` audit (`backend/src/eda.py`) checked all identifier columns inside the `45`-column cleaned dataset for both non-null completeness and strict row-level uniqueness (`Shipment ID`, `Tracking ID`, `Tracking Number`, `Order ID`, `Order Item ID`). None of those recognized shipment- or order-level identifier columns exist:

| Identifier Column | Unique Values | Unique per Row? | Recognized Unit Type | Mean Records / ID | Max Records / ID |
| --- | ---: | :---: | --- | ---: | ---: |
| `Category Id` | `51` | No | None | `3,539.59` | `24,551` |
| `Department Id` | `11` | No | None | `16,410.82` | `66,861` |
| `Customer Id` | `20,652` | No | None | `8.74` | `47` |
| `Order Customer Id` | `20,652` | No | None | `8.74` | `47` |

Consequently, the verified unit of observation is **`record`**. Every count and percentage throughout this paper and the deployed dashboard represents a **record-level delivery indicator**, never a verified unique physical shipment count or shipment-level SLA metric.

---

## 8. Data Preprocessing and Cleaning

The Phase 2 preprocessing pipeline (`backend/src/data_loader.py`, `backend/src/data_cleaning.py`, and `backend/src/utils.py`) transforms `dataset/raw/APL_Logistics.csv` into `dataset/processed/cleaned_logistics.csv` deterministically, with `0` rows deleted and strict immutability enforced on the raw file (including a guard inside `save_dataframe()` that refuses to overwrite the raw dataset).

### 8.1 Encoding Handling and Type Preservation

- **Fallback loader:** `load_data_with_metadata()` attempts `utf-8`, `cp1252`, and `latin-1` in sequence. The raw dataset required **`cp1252`** (UTF-8 decoding fails on legacy extended Latin characters), while the cleaned dataset is written in **`utf-8`**.
- **ZIP-code string preservation:** Raw `Customer Zipcode` was inferred as `float64` (dropping leading zeros on Puerto Rico and US Northeast 5-digit ZIP codes beginning with `0`, e.g., `0XXXX`). The cleaning pipeline formats all ZIP codes as 5-character zero-padded strings (`{5: 180519}`), and downstream loaders enforce `dtype={"Customer Zipcode": "string"}`.

### 8.2 Missing-Value Treatment and Shifted-Address Repair

Only two raw columns contained missing values (`11` total cells across `7,220,760` raw cells, `<0.0002%`):

| Column | Raw Missing Count | % of Rows | Strategy Applied | Remaining Missing |
| --- | ---: | ---: | --- | ---: |
| `Customer Lname` | `8` | `0.0044%` | Verified no matching `Customer Id` rows had non-null names; imputed with literal `'Unknown'` without inventing names and flagged via `missing_customer_lname` | `0` |
| `Customer Zipcode` | `3` | `0.0017%` | Detected shifted columns where numeric ZIP values appeared in `Customer State`; shifted `City`/`State`/`Zip` back to proper fields, set `Customer Street = 'Unknown'`, and flagged via `customer_address_repaired` | `0` |

Post-cleaning missing cells across the entire `180,519 × 45` dataset: **`0`**. Raw indices repaired: `[173807, 174338, 176932]` (shifted addresses) and `[174207, 174631, 174670, 177115, 177690, 177698, 178108, 180200]` (missing last names).

### 8.3 Duplicate Detection and Arithmetic Validation

- **Exact duplicate rows:** **`0`** (`0` rows removed).
- **Duration range validation:** `0` negative actual or scheduled shipping days; `0` non-*Same Day* rows with `0`-day actual (`5,080` *Same Day* rows) or `0`-day scheduled (`9,737` *Same Day* rows) durations.
- **Category & binary flag checks:** `Late_delivery_risk` strictly binary `{0, 1}` (`0` invalid); `Delivery Status` strictly within the `4` expected categories.
- **Financial consistency checks:** `0` rows with non-positive sales, quantities, or prices; `0` arithmetic errors exceeding tolerance on `Sales ≈ Product Price × Quantity`, `Order Item Total ≈ Sales − Discount`, or `Profit Ratio ≈ Benefit / Sales per customer`. Negative profits (`33,784` loss-making records) were retained as legitimate business outcomes rather than discarded.
- **Paired redundant columns:** `Sales per customer` ≡ `Order Item Total`, `Benefit per order` ≡ `Order Profit Per Order`, `Customer Id` ≡ `Order Customer Id`, and `Order Item Product Price` ≡ `Product Price` (`0` mismatches each); preserved intact in the local cleaned file.

### 8.4 Categorical Whitespace Normalization and Unresolved Issues

Repeated or leading/trailing whitespace was normalized (without changing business meanings) across five text columns:

| Column | Rows Normalized | Representative Issue |
| --- | ---: | --- |
| `Order Region` | `17,925` | Trailing/double spaces (e.g., `'South of  USA '`, `'US Center '`, `'West of USA '`) |
| `Customer Street` | `3,036` | Leading/trailing/repeated internal spaces |
| `Product Name` | `1,774` | Leading/trailing spaces |
| `Category Name` | `1,543` | Leading/trailing/repeated spaces |
| `Department Name` | `362` | Leading/trailing spaces |

Five derived helper flags were added to the cleaned dataset (`40 → 45` columns): `customer_address_repaired` (`3` flagged), `missing_customer_lname` (`8`), `shipping_days_diff` (`Days for shipping (real) − Days for shipment (scheduled)`), `is_canceled_shipment` (`7,754`), and `canceled_late_duration_flag` (`4,423`).

**Unresolved Source-Data Issues Preserved Transparently:**
- **US/Puerto Rico geocoding anomalies:** `105` rows with `Longitude > 0` and `9` rows with `Latitude < 0` retained unmodified; coordinates excluded from mapping.
- **Canceled rows with late durations:** `4,423` canceled records have `duration_diff > 0` while `Late_delivery_risk == 0`; raw flag **never** overwritten.
- **Duplicate category name mapping:** `'Electronics'` maps to two distinct IDs (`13` and `37`); preserved unmodified.
- **Country label convention:** `'EE. UU.'` retained as the original label for the United States in `Customer Country`.

---

## 9. Exploratory Data Analysis

Following Tukey's (1977) exploratory data analysis philosophy, Phase 3 (`backend/src/eda.py`) examined distributions, anomalies, and cross-dimensional comparisons prior to formal KPI definition. All results below come directly from the approved aggregate reports (`backend/reports/eda/eda_report.md` and companion CSVs), using the duration difference:

$$d_i = \text{Days for shipping (real)}_i - \text{Days for shipment (scheduled)}_i$$

where $d_i < 0$ is **Early**, $d_i = 0$ is **On Time** (by duration), and $d_i > 0$ is **Delayed**.

### 9.1 Overall Delivery Outcome and Duration Distributions

| Scope | Early (`d < 0`) | Exact On Time (`d = 0`) | Delayed (`d > 0`) | Total Denominator |
| --- | ---: | ---: | ---: | ---: |
| **All Records** | `43,366` (`24.02%`) | `33,753` (`18.70%`) | `103,400` (`57.28%`) | `180,519` |
| **Non-Canceled Records** | `41,592` (`24.07%`) | `32,196` (`18.64%`) | `98,977` (`57.29%`) | `172,765` |
| **Canceled Records** | `1,774` (`22.88%`) | `1,557` (`20.08%`) | `4,423` (`57.04%`) | `7,754` |

Across all `180,519` records, `Delivery Status` comprises `Late delivery` (`98,977`, `54.83%`), `Advance shipping` (`41,592`, `23.04%`), `Shipping on time` (`32,196`, `17.84%`), and `Shipping canceled` (`7,754`, `4.30%`). Crucially, the exact signed duration-difference distribution spans discrete integer values from `-2` to `+4` days: `-2` (`21,666`), `-1` (`21,700`), `0` (`33,753`), `+1` (`60,647`), `+2` (`28,718`), `+3` (`7,052`), and `+4` (`6,983`).

| Scope | Metric (Days) | Count | Mean | Median | Std Dev | Min | Q25 | Q75 | Max |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All Records | Actual shipping days | `180,519` | `3.4977` | `3.0` | `1.6237` | `0.0` | `2.0` | `5.0` | `6.0` |
| All Records | Scheduled shipping days | `180,519` | `2.9318` | `4.0` | `1.3744` | `0.0` | `2.0` | `4.0` | `4.0` |
| All Records | Signed `duration_diff` | `180,519` | `0.5658` | `1.0` | `1.4910` | `-2.0` | `0.0` | `1.0` | `4.0` |
| All Records | Positive delay (`d > 0`) | `103,400` | `1.6167` | `1.0` | `0.8820` | `1.0` | `1.0` | `2.0` | `4.0` |
| Non-Canceled | Actual shipping days | `172,765` | `3.4986` | `3.0` | `1.6234` | `0.0` | `2.0` | `5.0` | `6.0` |
| Non-Canceled | Scheduled shipping days | `172,765` | `2.9331` | `4.0` | `1.3734` | `0.0` | `2.0` | `4.0` | `4.0` |
| Non-Canceled | Signed `duration_diff` | `172,765` | `0.5655` | `1.0` | `1.4932` | `-2.0` | `0.0` | `1.0` | `4.0` |
| Non-Canceled | Positive delay (`d > 0`) | `98,977` | `1.6182` | `1.0` | `0.8825` | `1.0` | `1.0` | `2.0` | `4.0` |
| Canceled | Signed `duration_diff` | `7,754` | `0.5727` | `1.0` | `1.4394` | `-2.0` | `0.0` | `1.0` | `4.0` |
| Canceled | Positive delay (`d > 0`) | `4,423` | `1.5844` | `1.0` | `0.8704` | `1.0` | `1.0` | `2.0` | `4.0` |

This distinction highlights why signed averages mislead: across non-canceled records, the mean signed duration difference is `0.5655` days because `41,592` early deliveries (`-1` or `-2` days) offset late deliveries, whereas the mean overrun *among delayed records only* is nearly triple at **`1.6182` days**.

### 9.2 Non-Canceled `Order Status` Distribution and Cancellation Patterns

Within the `172,765` non-canceled records, only **`59,491` (`34.43%`)** hold `Order Status == "COMPLETE"`; the remaining **`113,274` (`65.57%`)** hold `PENDING_PAYMENT` (`39,832`, `23.06%`), `PROCESSING` (`21,902`, `12.68%`), `PENDING` (`20,227`, `11.71%`), `CLOSED` (`19,616`, `11.35%`), `ON_HOLD` (`9,804`, `5.67%`), or `PAYMENT_REVIEW` (`1,893`, `1.10%`). This discovery directly motivated Phase 4's strict primary cohort definition rather than equating *non-canceled* with *completed*.

Among the `7,754` canceled records (`4.30%` of all `180,519` records), `3,692` (`47.61%`) carry `Order Status = CANCELED` and `4,062` (`52.39%`) carry `Order Status = SUSPECTED_FRAUD`. **Every** canceled record carries `Late_delivery_risk == 0`, even though `4,423` (`57.04%` of canceled rows) exhibit positive duration differences (`4,423` total disagreements against `d > 0`; `100.00%` agreement across non-canceled rows).

### 9.3 Exploratory Cross-Dimensional Summary (Non-Canceled Reference)

- **Shipping Modes (`non_canceled_records`):** Markedly disparate delay rates emerged: **First Class** `100.00%` (`26,513 / 26,513`, scheduled `1.0` d, actual `2.0` d, avg positive delay `1.0` d); **Second Class** `79.83%` (`n = 33,806`, scheduled `2.0` d, actual `3.993` d, avg positive delay `2.497` d); **Same Day** `47.93%` (`n = 9,293`, scheduled `0.0` d, actual `0.479` d, avg positive delay `1.0` d); and **Standard Class** `39.77%` (`n = 103,153`, scheduled `4.0` d, actual `3.994` d, avg positive delay `1.507` d). Cancellation rates ranged from `4.00%` (*Second Class*) to `4.68%` (*First Class*).
- **Regions (`23` `Order Region` values):** Highest non-canceled delay rates occurred in *Central Africa* (`60.15%`, `n = 1,616`), *Western Europe* (`58.53%`, `n = 25,867`), *South of USA* (`58.52%`, `n = 3,855`), *South Asia* (`58.35%`, `n = 7,455`), and *East of USA* (`58.17%`, `n = 6,617`). Lowest occurred in *Caribbean* (`55.53%`, `n = 7,951`), *West Africa* (`54.69%`, `n = 3,571`), and *Canada* (`51.60%`, `n = 907`). Extreme country-level rates (`100.0%` in *Luxemburgo* `n = 10`, *Laos* `n = 6`, *Armenia* `n = 5`, *Eritrea* `n = 2`, etc.) reflect tiny sample counts rather than confirmed systemic bottlenecks.
- **Markets (`5` values):** Non-canceled delay rates spanned only `0.85` percentage points, from *Africa* (`56.84%`, `n = 11,154`) and *LATAM* (`56.87%`, `n = 49,309`) to *Pacific Asia* (`57.38%`, `n = 39,585`), *USCA* (`57.41%`, `n = 24,627`), and *Europe* (`57.69%`, `n = 48,090`).
- **Customer Segments (`3` values):** Non-canceled delay rates clustered within `0.51` percentage points: *Corporate* (`57.08%`, `n = 52,528`), *Consumer* (`57.31%`, `n = 89,420`), and *Home Office* (`57.59%`, `n = 30,817`).

Twelve aggregate PNG diagnostic figures (`01_duration_classification_distribution.png` through `12_canceled_vs_non_canceled.png`) were generated under `backend/reports/eda/figures/`.

---

## 10. KPI Framework and Methodology

Consistent with established supply chain performance measurement guidelines requiring transparent formulas, explicit scope boundaries, and aligned denominators (Beamon, 1999; Gunasekaran et al., 2004), Phase 4 (`backend/src/analytics.py`) formalizes five record-level KPIs.

### 10.1 Cohort Definitions

Let $\mathcal{D}$ denote the validated dataset ($|\mathcal{D}| = 180{,}519$). For each record $i \in \mathcal{D}$, let $t_i^{\text{real}}$ be `Days for shipping (real)`, $t_i^{\text{sched}}$ be `Days for shipment (scheduled)`, $d_i = t_i^{\text{real}} - t_i^{\text{sched}}$, and $r_i \in \{0, 1\}$ be `Late_delivery_risk`.

- **Primary Eligible KPI Cohort ($\mathcal{E}$):**
  $$\mathcal{E} = \left\{ i \in \mathcal{D} \;\middle|\; \text{OrderStatus}_i = \text{"COMPLETE"} \;\land\; \text{DeliveryStatus}_i \neq \text{"Shipping canceled"} \;\land\; \text{finite}(t_i^{\text{real}}, t_i^{\text{sched}}) \right\}$$
  In the full dataset, $|\mathcal{E}| = 59{,}491$ (`0` invalid/non-finite duration rows excluded). `CLOSED` (`19,616` rows) and other non-`COMPLETE` statuses are explicitly **excluded** rather than assumed complete.
- **Supporting Non-Canceled Reference Cohort ($\mathcal{N}$):** All non-canceled records with finite durations ($|\mathcal{N}| = 172{,}765$), reported separately for reconciliation with Phase 3.
- **Canceled Cohort ($\mathcal{C}$):** Records with `Delivery Status == "Shipping canceled"` ($|\mathcal{C}| = 7{,}754$), excluded from primary delivery KPIs and used strictly for accounting and cancellation percentages (where the denominator is **all** records in the corresponding group).

### 10.2 Formal KPI Definitions

#### KPI 1 — On-Time Delivery Rate (%)
- **Type:** Standard descriptive record-level delivery indicator.
- **Formula:**
  $$\text{OTD}(\mathcal{E}) = \frac{|\{i \in \mathcal{E} : d_i \le 0\}|}{|\mathcal{E}|} \times 100$$
- **Variables & Denominator:** Numerator sums **Early** ($d_i < 0$) and **Exact On-Time** ($d_i = 0$) eligible records; denominator is $|\mathcal{E}|$. Complement is the **Delayed Record Rate** ($\text{DR}_{\mathcal{E}} = \frac{|\{i \in \mathcal{E} : d_i > 0\}|}{|\mathcal{E}|} \times 100$).
- **Interpretation:** Share of eligible `COMPLETE` records meeting or beating scheduled shipping duration.
- **Limitations:** Record-level only; excludes non-`COMPLETE` statuses; no calendar SLA timestamps exist.

#### KPI 2 — Average Positive Delivery Delay (Days)
- **Type:** Standard descriptive conditional duration metric.
- **Formula:**
  $$\overline{d}^+_{\mathcal{E}} = \frac{\sum_{i \in \mathcal{E},\; d_i > 0} d_i}{|\{i \in \mathcal{E} : d_i > 0\}|}$$
- **Variables & Denominator:** Numerator is total positive delay days among delayed eligible records; denominator is count of delayed eligible records ($|\{i \in \mathcal{E} : d_i > 0\}|$). Early and exact on-time rows are excluded from this conditional average and reported separately via the overall signed mean duration difference ($\frac{1}{|\mathcal{E}|}\sum_{i \in \mathcal{E}} d_i$).
- **Interpretation:** Expected schedule overrun in days *given* that a record is delayed.
- **Limitations:** Discrete integer day units (`1–4` days) mask intra-day variation (e.g., hours late).

#### KPI 3 — Late Delivery Risk Ratio (%)
- **Type:** Source-supplied binary flag ratio (**not** an independent prediction model).
- **Formula:**
  $$\text{LDRR}(\mathcal{E}) = \frac{|\{i \in \mathcal{E} : r_i = 1\}|}{|\mathcal{E}|} \times 100$$
- **Variables & Denominator:** Numerator counts eligible records with source flag `Late_delivery_risk == 1`; denominator is $|\mathcal{E}|$.
- **Calculation Scope:** Computed at the overall primary-cohort level (`COMPLETE` & non-canceled) and supporting overall non-canceled reference level only. Separate grouped source-risk-ratio columns are intentionally omitted because the flag is redundant with $d_i > 0$ inside non-canceled cohorts.
- **Interpretation & Critical Limitation:** Must **not** be interpreted as a machine-learning prediction, AI risk score, or probability of future delay. Consistency auditing confirms `0` disagreements against $d_i > 0$ across both $\mathcal{E}$ and $\mathcal{N}$.

#### KPI 4 — Shipping Mode Efficiency Index *(Project-Defined)*
- **Type:** **Project-defined comparative descriptive index** (`0–100` scale; *not* an externally standardized industry index).
- **Formula:** For shipping mode $m$ with primary eligible subset $\mathcal{E}_m$ and dynamic cohort-wide maximum positive delay $d^+_{\max,\mathcal{E}} = \max_{i \in \mathcal{E}} \max(d_i, 0)$:
  $$\text{SMEI}_m = 100 \times \left(1 - \frac{\sum_{i \in \mathcal{E}_m} \max(d_i, 0)}{|\mathcal{E}_m| \times d^+_{\max,\mathcal{E}}}\right)$$
- **Edge-Case Convention:** Empty mode → undefined (`None`/`NaN`). If $d^+_{\max,\mathcal{E}} = 0$ (no delayed records anywhere in the filtered primary cohort), index is set to `100.0` (`NO_POSITIVE_DELAY_BASELINE`).
- **Denominator:** Mode-specific exposure $|\mathcal{E}_m| \times d^+_{\max,\mathcal{E}}$ (not the overall cohort count). Cancellation % is reported separately using *all* mode records (`total_mode_records`).
- **Interpretation:** Higher score indicates a smaller normalized positive-delay burden per eligible record relative to the worst single-record overrun (`4.0` days unfiltered). Early records contribute `0` positive delay days.
- **Limitations:** Sensitive to the common cohort normalizer $d^+_{\max,\mathcal{E}}$ (which recalculates dynamically under dashboard filters); descriptive only, not causal.

#### KPI 5 — Regional Delay Index *(Project-Defined)*
- **Type:** **Project-defined comparative descriptive index** (*not* an externally standardized industry index).
- **Formula:** For group $g$ (`Order Region` primarily; supporting `Market` and `Customer Segment` tables) with group delayed rate $\text{DR}_g = \frac{|\{i \in \mathcal{E}_g : d_i > 0\}|}{|\mathcal{E}_g|} \times 100$:
  $$\text{RDI}_g = \left(\frac{\text{DR}_g}{\text{DR}_{\mathcal{E}}}\right) \times 100$$
- **Sample-Size Flagging & Edge Cases:** Groups with $|\mathcal{E}_g| < 30$ are retained (never dropped) and flagged `LOW_VOLUME`. If $|\mathcal{E}_g| = 0$ or $\text{DR}_{\mathcal{E}} = 0$, the index is left undefined (`None`/`NaN`).
- **Interpretation:** `100.0` equals the primary cohort average delay rate; values `> 100` indicate above-average delay frequency; values `< 100` indicate below-average delay frequency.
- **Limitations:** Omits `Latitude`/`Longitude` due to geocoding anomalies; small filtered groups can yield unstable index swings.

---

## 11. Analytical Results

All values below are reproduced verbatim from the approved Phase 4 aggregate reports (`backend/reports/phase4/kpi_summary.csv`, `cohort_reconciliation.csv`, `shipping_mode_kpis.csv`, `regional_kpis.csv`, `market_kpis.csv`, and `customer_segment_kpis.csv`).

### 11.1 Cohort Reconciliation Summary

| Cohort Partition | Record Count | % of All `180,519` | Included in Primary KPIs? |
| --- | ---: | ---: | :---: |
| Primary Eligible (`COMPLETE` & Non-Canceled, finite durations) | **`59,491`** | `32.96%` | **Yes** |
| Excluded: Non-`COMPLETE` Non-Canceled (`CLOSED`, `PENDING_PAYMENT`, `PROCESSING`, `PENDING`, `ON_HOLD`, `PAYMENT_REVIEW`) | `113,274` | `62.75%` | No *(in Ref Cohort)* |
| Excluded: Canceled (`CANCELED`: `3,692`; `SUSPECTED_FRAUD`: `4,062`) | `7,754` | `4.30%` | No *(tracked separately)* |
| Excluded: Invalid / Non-Finite Duration Rows | `0` | `0.00%` | No |
| **Total Reconciled Dataset** | **`180,519`** | **`100.00%`** | — |

The supporting non-canceled reference cohort ($\mathcal{N}$) totals `172,765` records (`59,491 + 113,274`).

### 11.2 Headline KPI Results (Primary Eligible Cohort vs. Reference Cohort)

| KPI ID | Metric | Primary Eligible (`COMPLETE`, `n = 59,491`) | Numerator / Denominator | Non-Canceled Reference (`n = 172,765`) |
| --- | --- | ---: | --- | ---: |
| **KPI-1** | **On-Time Delivery Rate** (Early + Exact) | **`42.5140%`** | `25,292 / 59,491` | `42.71%` (`73,788 / 172,765`) |
| KPI-1a | Early Record Rate (`d < 0`) | `23.7616%` | `14,136 / 59,491` | `24.07%` (`41,592 / 172,765`) |
| KPI-1b | Exact On-Time Duration Rate (`d = 0`) | `18.7524%` | `11,156 / 59,491` | `18.64%` (`32,196 / 172,765`) |
| KPI-1c | Delayed Record Rate (`d > 0`) | **`57.4860%`** | `34,199 / 59,491` | `57.29%` (`98,977 / 172,765`) |
| **KPI-2** | **Average Positive Delivery Delay** | **`1.5969` days** | `54,614.0 / 34,199` | `1.6182` days (`160,163.0 / 98,977`) |
| KPI-2a | Median Positive Delay | `1.0` day | — (`n = 34,199`) | `1.0` day |
| KPI-2b | Maximum Positive Delay *(KPI-4 normalizer)* | `4.0` days | — (`n = 34,199`) | `4.0` days |
| KPI-2c | Overall Mean Signed Duration Diff | `0.5623` days | — (`n = 59,491`) | `0.5655` days |
| **KPI-3** | **Late Delivery Risk Ratio** *(source flag)* | **`57.4860%`** | `34,199 / 59,491` (`0` conflicts) | `57.29%` (`98,977 / 172,765`; `0` conflicts) |
| **KPI-4** | **Shipping Mode Efficiency Index** *(range)* | **`51.3213–88.1163`** | Mode-specific (Table 11.3) | — |
| **KPI-5** | **Regional Delay Index** *(range)* | **`94.3260–106.1378`** | Benchmark `57.4860%` (Table 11.4) | — |

The primary and reference cohorts track closely (within `0.20` percentage points on OTD and `0.0213` days on average positive delay), confirming that restricting to `COMPLETE` status preserves the overall distributional profile while upholding strict lifecycle-status hygiene.

### 11.3 Shipping Mode Performance (KPI-4)

| Shipping Mode | All Records | Canceled (`% of All`) | Eligible (`COMPLETE`) | Early (`%`) | Exact On Time (`%`) | Delayed (`%`) | Avg Pos. Delay (d) | Total Pos. Delay (d) | Efficiency Index (`0–100`) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Same Day** | `9,737` | `444` (`4.56%`) | `3,164` | `0` (`0.00%`) | `1,660` (`52.47%`) | `1,504` (`47.53%`) | `1.0000` | `1,504.0` | **`88.1163`** |
| **Standard Class** | `107,752` | `4,599` (`4.27%`) | `35,365` | `14,136` (`39.97%`) | `7,142` (`20.20%`) | `14,087` (`39.83%`) | `1.4985` | `21,109.0` | **`85.0778`** |
| **First Class** | `27,814` | `1,301` (`4.68%`) | `9,307` | `0` (`0.00%`) | `0` (`0.00%`) | `9,307` (`100.00%`) | `1.0000` | `9,307.0` | **`75.0000`** |
| **Second Class** | `35,216` | `1,410` (`4.00%`) | `11,655` | `0` (`0.00%`) | `2,354` (`20.20%`) | `9,301` (`79.80%`) | `2.4400` | `22,694.0` | **`51.3213`** |

**Interpretation:** KPI-4 reveals a striking operational nuance obscured by raw delay rates alone. Although **First Class** posts the *highest* delay frequency (`100.00%` of eligible records late), every delayed First Class record is exactly `1.0` day late, yielding an Efficiency Index of **`75.0000`**. Conversely, **Second Class** exhibits a lower delay frequency (`79.80%`) yet suffers an average positive delay of **`2.4400` days** and accounts for the *largest absolute positive-delay burden* across the entire dataset (`22,694` days despite having fewer than one-third the eligible volume of Standard Class!), dragging its Efficiency Index down to **`51.3213`**. **Same Day** ranks highest (`88.1163`) because delays, though affecting `47.53%` of records, are strictly bounded at `1.0` day. **Standard Class** accounts for **`59.45%` of the primary eligible cohort (`35,365 / 59,491`)** and achieves the lowest delay rate (`39.83%`) and second-highest Efficiency Index (`85.0778`), aided by `14,136` early records (`39.97%`—the *only* mode with early arrivals). Cancellation rates are relatively uniform across modes (`4.00%–4.68%`).

### 11.4 Regional Performance (KPI-5 — All 23 Regions, Primary Eligible Cohort)

Zero regions fall below the `LOW_VOLUME` threshold (`< 30` eligible records) in the unfiltered dataset (smallest: *Central Asia*, `n = 186`).

| Order Region | All Records | Canceled (`% of All`) | Eligible | Delayed | Delayed `%` | Avg Pos. Delay (d) | Regional Delay Index |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| South of USA | `4,045` | `190` (`4.70%`) | `1,321` | `806` | `61.01%` | `1.6141` | **`106.1378`** |
| East of USA | `6,915` | `298` (`4.31%`) | `2,406` | `1,453` | `60.39%` | `1.5864` | `105.0529` |
| Central Asia | `553` | `11` (`1.99%`) | `186` | `112` | `60.22%` | `1.6429` | `104.7473` |
| Southeast Asia | `9,539` | `403` (`4.22%`) | `3,037` | `1,825` | `60.09%` | `1.5671` | `104.5336` |
| South Asia | `7,731` | `276` (`3.57%`) | `2,570` | `1,542` | `60.00%` | `1.6187` | `104.3732` |
| Western Europe | `27,109` | `1,242` (`4.58%`) | `8,929` | `5,258` | `58.89%` | `1.6137` | `102.4367` |
| US Center | `5,887` | `234` (`3.97%`) | `2,006` | `1,180` | `58.82%` | `1.5805` | `102.3267` |
| Eastern Europe | `3,920` | `135` (`3.44%`) | `1,355` | `797` | `58.82%` | `1.4768` | `102.3191` |
| Southern Africa | `1,157` | `57` (`4.93%`) | `409` | `237` | `57.95%` | `1.7046` | `100.8005` |
| Northern Europe | `9,792` | `384` (`3.92%`) | `3,295` | `1,908` | `57.91%` | `1.6090` | `100.7305` |
| West Asia | `6,009` | `263` (`4.38%`) | `1,924` | `1,112` | `57.80%` | `1.5710` | `100.5397` |
| West of USA | `7,993` | `398` (`4.98%`) | `2,704` | `1,552` | `57.40%` | `1.6488` | `99.8442` |
| Southern Europe | `9,431` | `401` (`4.25%`) | `3,066` | `1,751` | `57.11%` | `1.5637` | `99.3463` |
| Eastern Asia | `7,280` | `307` (`4.22%`) | `2,268` | `1,293` | `57.01%` | `1.6164` | `99.1730` |
| Central Africa | `1,677` | `61` (`3.64%`) | `587` | `334` | `56.90%` | `1.5389` | `98.9797` |
| Oceania | `10,148` | `415` (`4.09%`) | `3,404` | `1,933` | `56.79%` | `1.5980` | `98.7825` |
| North Africa | `3,232` | `146` (`4.52%`) | `1,087` | `615` | `56.58%` | `1.4179` | `98.4200` |
| Central America | `28,341` | `1,167` (`4.12%`) | `9,271` | `5,211` | `56.21%` | `1.6060` | `97.7760` |
| East Africa | `1,852` | `71` (`3.83%`) | `632` | `351` | `55.54%` | `1.6296` | `96.6113` |
| Caribbean | `8,318` | `367` (`4.41%`) | `2,694` | `1,475` | `54.75%` | `1.6325` | `95.2428` |
| Canada | `959` | `52` (`5.42%`) | `280` | `153` | `54.64%` | `1.6601` | `95.0542` |
| South America | `14,935` | `751` (`5.03%`) | `4,758` | `2,595` | `54.54%` | `1.5811` | `94.8748` |
| West Africa | `3,696` | `125` (`3.38%`) | `1,302` | `706` | `54.22%` | `1.6317` | **`94.3260`** |

**Interpretation:** Regional delay indices span **`11.81` index points** (`94.33–106.14`), notably narrower than the spread across shipping modes (`36.80` points on KPI-4 and `60.17` percentage points on delayed rate). Notably, *Western Europe* (`n = 8,929`, `5,258` delayed, `8,485` total delay days) and *Central America* (`n = 9,271`, `5,211` delayed, `8,369` total delay days) together represent **`30.86%`** of total primary positive-delay days (`16,854 / 54,614`), whereas *South of USA* has the highest relative rate (`106.14`) but contributes only `1,301` delay days (`2.38%`). Distinguishing **relative rate** from **absolute volume burden** is essential for operational prioritization. Cancellation rates range from `1.99%` (*Central Asia*) to `5.42%` (*Canada*).

### 11.5 Market and Customer-Segment Results (Primary Eligible Cohort)

| Market | All Records | Canceled (`% of All`) | Eligible | Delayed (`%`) | Avg Pos. Delay (d) | Total Pos. Delay (d) | Delay Index |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| USCA | `25,799` | `1,172` (`4.54%`) | `8,717` | `5,144` (`59.01%`) | `1.6104` | `8,284.0` | `102.6530` |
| Pacific Asia | `41,260` | `1,675` (`4.06%`) | `13,389` | `7,817` (`58.38%`) | `1.5947` | `12,466.0` | `101.5617` |
| Europe | `50,252` | `2,162` (`4.30%`) | `16,645` | `9,714` (`58.36%`) | `1.5925` | `15,470.0` | `101.5201` |
| Africa | `11,614` | `460` (`3.96%`) | `4,017` | `2,243` (`55.84%`) | `1.5667` | `3,514.0` | `97.1327` |
| LATAM | `51,594` | `2,285` (`4.43%`) | `16,723` | `9,281` (`55.50%`) | `1.6033` | `14,880.0` | `96.5425` |

| Customer Segment | All Records | Canceled (`% of All`) | Eligible | Early (`%`) | Exact On Time (`%`) | Delayed (`%`) | Avg Pos. Delay (d) | Total Pos. Delay (d) | Delay Index |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Consumer | `93,504` | `4,084` (`4.37%`) | `30,842` | `7,192` (`23.32%`) | `5,866` (`19.02%`) | `17,784` (`57.66%`) | `1.5915` | `28,303.0` | `100.3055` |
| Home Office | `32,226` | `1,409` (`4.37%`) | `10,647` | `2,581` (`24.24%`) | `1,938` (`18.20%`) | `6,128` (`57.56%`) | `1.6119` | `9,878.0` | `100.1220` |
| Corporate | `54,789` | `2,261` (`4.13%`) | `18,002` | `4,363` (`24.24%`) | `3,352` (`18.62%`) | `10,287` (`57.14%`) | `1.5975` | `16,433.0` | `99.4045` |

Both market and customer-segment delay indices fall tightly around `100` (`96.54–102.65` across markets; `99.40–100.31` across segments). Delay performance appears broadly uniform across customer tiers, showing that observed performance differences are far more pronounced across shipping modes than across customer segments or markets; descriptive comparisons do not establish causality.

---

## 12. Dashboard Architecture

The application implements a decoupled three-folder architecture (`frontend/`, `backend/`, `dataset/`) keeping presentation, analytics, testing, and data storage cleanly isolated.

```mermaid
flowchart LR
    LocalCSV["Local CSV\n(dataset/processed/cleaned_logistics.csv)\n180,519 x 45, gitignored"]
    HF["Hugging Face Public Dataset\n(cleaned_logistics_public.csv)\n180,519 x 10, CC BY 4.0"]
    Loader["backend/src/data_loader.py\n(Local-first + urllib fallback,\nschema validation)"]
    Engine["backend/src/analytics.py\n+ eda.py (Phase 4 KPIs,\ncohorts, reconciliation)"]
    Cache["frontend/dashboard_utils.py\n(@st.cache_data(max_entries=1),\nfilters, PII guard, _compact_html)"]
    Theme["frontend/theme_manager.py\n(Light & Dark palettes, CSS,\nPlotly & Styler theming)"]
    Pages["Streamlit Multipage UI\n(app.py + 5 pages)"]
    LocalCSV -->|"Priority 1"| Loader
    HF -->|"Priority 2 (no auth)"| Loader
    Loader --> Cache
    Cache --> Engine
    Engine --> Pages
    Theme --> Pages
```

The analytical backend builds on Pandas for tabular data processing (McKinney, 2010), NumPy for vectorized numerical computation (Harris et al., 2020), Matplotlib (Hunter, 2007) and Seaborn (Waskom, 2021) for static Phase 3 diagnostic figures, Plotly for interactive browser charts (Plotly Technologies Inc., n.d.), and Streamlit for multipage web delivery (Streamlit Inc., n.d.).

### Key Architectural Components

- **Backend Analytical Layer (`backend/src/`):**
  - `data_loader.py`: Resolves project-relative paths; implements encoding fallback (`utf-8` → `cp1252` → `latin-1`), raw-file overwrite protection, `PUBLIC_DATASET_URL` env-var override, `DEFAULT_PUBLIC_DATASET_URL` pointing to Hugging Face, `REQUIRED_PUBLIC_COLUMNS` schema validation, and `timeout=30` standard-library `urllib` HTTP loading (avoiding `huggingface_hub` in production dependencies).
  - `data_cleaning.py` & `utils.py`: Deterministic Phase 2 cleaning pipeline, helper flags, and report generation.
  - `eda.py`: Unit-of-observation audit, duration classification, non-canceled/canceled separation, and Phase 3 EDA figure/report generation.
  - `analytics.py`: Authoritative Phase 4 KPI engine (`build_kpi_cohorts()`, `build_cohort_reconciliation()`, KPI 1–5 functions, and aggregate report generation). Zero KPI formulas are duplicated in the frontend.
- **Shared Frontend Layer (`frontend/`):**
  - `dashboard_utils.py`: Implements local-first/public-URL data loading with `@st.cache_data(max_entries=1)`, four shared sidebar filters (`Market`, `Order Region`, `Shipping Mode`, `Customer Segment`), persistent session-state synchronization, dynamic recalculation of KPI-4's normalizer and KPI-5's benchmark on every filter change, `ensure_no_pii_columns()` export guard, graceful empty-state handling, and `_compact_html()` rendering protection preventing CommonMark from breaking HTML cards into literal code blocks.
  - `theme_manager.py`: Centralizes Light Mode (`#F6F9FF` page, `#F0F5FC` sidebar, `#102B5C` navy, `#2563EB` blue, `#DBEAFE` tags) and Dark Mode (`#0F172A` page, `#162033` sidebar, `#1E293B` cards, `#38BDF8` accent, `#1E3A5F` tags — avoiding pure `#000000`), a persistent sidebar `st.segmented_control` theme switcher isolated from filter state, 12 inline SVG icons, high-specificity stable CSS selectors (zero hashed Emotion classes, zero `#FF4B4B`), theme-matched Plotly templates (`plotly_white` / `plotly_dark`), dark/light-safe heatmap colorscales, and Pandas `Styler` table theming.
  - `.streamlit/config.toml`: Sets static Light Mode defaults (`primaryColor = "#2563EB"`, `backgroundColor = "#F6F9FF"`, `secondaryBackgroundColor = "#F0F5FC"`, `textColor = "#172B4D"`, `gatherUsageStats = false`).

---

## 13. Dashboard Pages

All five analytical pages plus the executive landing page (`frontend/app.py`) share persistent sidebar filters, theme switching, dynamic cohort recalculation, and restriction of displayed outputs to aggregate non-identifying metrics:

1. **Executive Landing Page (`frontend/app.py`):** Displays the hero banner, cohort & privacy methodology banner, seven executive KPI cards (4-card + 3-card responsive rows with semantic accents and inline SVG badges), and navigation cards summarizing all five analytical views.
2. **Page 1 — Delivery Overview (`1_Delivery_Overview.py`):** Six primary KPI cards (`Eligible`, `OTD`, `Delayed`, `Avg Positive Delay`, `Late Delivery Risk Ratio`, `Cancellation Rate`), three Plotly visualizations (Early vs. Exact On-Time vs. Delayed bar chart, all-record `Delivery Status` horizontal bar chart, grouped Actual vs. Scheduled shipping-days chart), four Cohort Summary & Reconciliation KPI cards, an expandable `Order Status × Delivery Status` reconciliation table, and dynamically computed operational highlights.
3. **Page 2 — Delay Risk Analysis (`2_Delay_Risk_Analysis.py`):** Prominent methodology warning clarifying that `Late_delivery_risk` is a source-supplied flag rather than a predictive model; four KPI cards; five Plotly visualizations (duration classification, signed duration-difference histogram, positive-delay magnitude distribution, and two theme-adapted `Late_delivery_risk × duration_class` heatmaps for primary eligible and canceled cohorts); a bidirectional disagreement audit table (`(duration_diff > 0) != (Late_delivery_risk == 1)`); and dynamic disagreement summary.
4. **Page 3 — Shipping Mode Comparison (`3_Shipping_Mode_Comparison.py`):** KPI-4 project-defined index notice disclosing the active filtered `global_max_positive_delay_days`; four Plotly charts (Delayed Rate % with eligible denominators, Shipping Mode Efficiency Index `0–100`, Average Positive Delay among delayed records, and Cancellation % using all mode records); and the full aggregate shipping-mode KPI table.
5. **Page 4 — Regional Analysis (`4_Regional_Analysis.py`):** Explicitly documents exclusion of `Latitude`/`Longitude` (no coordinate maps rendered); surfaces `LOW_VOLUME` warnings when filtered regions drop below `30` eligible records; renders two dynamic-height horizontal Plotly bar charts (Regional Delayed Rate % with cohort-average reference line and Regional Delay Index vs. benchmark `100`); and provides a sortable aggregate regional table.
6. **Page 5 — Customer Segment Analysis (`5_Customer_Segment_Analysis.py`):** Segment KPI cards; four Plotly charts (100% stacked duration breakdown, Segment Delay Index with safe `N/A` handling for undefined values, Total Positive Delay Days with safe `"No delayed records"` labeling avoiding misleading `avg 0.00d` outputs, and Cancellation % across all segment records); and the aggregate segment KPI table.

---

## 14. Testing and Validation

Quality assurance evolved systematically from Phase 2 unit tests through Phase 6 comprehensive validation (`59` tests, commit `9535af6`), Phase 7 public URL loader tests (`65` tests, commit `2546024`), Light/Dark theme tests (`76` tests, commits `5bc1f92` and `d34a1ad`), and HTML rendering regression tests (`78` tests, commit `4edcd9c`).

### 14.1 Latest Verified Automated Test Suite (`4edcd9c`)

| Test Module | Tests | Scope Verified |
| --- | ---: | --- |
| `backend/tests/test_analytics.py` | `11` | Cohort eligibility, non-finite duration exclusion, KPI 1–5 hand-worked formulas, empty/zero-delay edge cases, invalid input rejection, Phase 4 output reproducibility |
| `backend/tests/test_dashboard.py` | `8` | Filter options, empty filters, dynamic benchmark recalculation, PII column blocker, unfiltered Phase 4 KPI parity, `N/A` index formatting, bidirectional canceled disagreements, missing-average delay labels |
| `backend/tests/test_data_cleaning.py` | `10` | Whitespace normalization, zero-padded ZIP codes, missing-value analysis, duplicates, shifted-address repair, region standardization, canceled discrepancy flags, reproducibility, Phase 2 output generation |
| `backend/tests/test_data_loader.py` | `6` | Default raw path, missing-file error, `cp1252` fallback, `utf-8` loading, parent-directory creation, raw overwrite guard |
| `backend/tests/test_eda.py` | `19` | Duration calculations, classifications, canceled separation, risk vs. duration, mode/region/market/segment aggregations, non-canceled `Order Status`, strict unit-of-observation ID validation (rejecting non-order IDs, nulls, blanks), missing risk validation, ZIP string preservation, reproducibility |
| `backend/tests/test_public_dataset_loader.py` | `6` | Local-first priority, mocked unauthenticated HTTP load, schema validation, HTTP/URL/empty error handling, `@st.cache_data` single-download caching, excluded identifying-column check and KPI parity on `cleaned_logistics_public.csv` |
| `backend/tests/test_theme_manager.py` | `13` | Light/Dark palette parity & hygiene, stable CSS selectors & responsive breakpoints, Plotly/heatmap adaptation, DataFrame `Styler` theming, Light/Dark `AppTest` across all 6 scripts, cross-page theme + filter persistence + reset isolation, zero-delay & empty-state Dark Mode checks, CommonMark HTML-break regression across all 6 scripts, `_compact_html()` unit test |
| `backend/tests/test_validation_regression.py` | `5` | Raw SHA-256 & `cp1252` integrity, full cleaning pipeline reproducibility, Phase 4 full-dataset regression & reconciliation, real zero-delay segment regression (`Central Africa` + `Same Day` → `Home Office`), cross-page filter persistence & reset |
| **Total** | **`78`** | **`78 passed, 0 failed` (`186.00s`, Windows 11, Python `3.14.0`, pytest `9.1.1`)** |

### 14.2 Phase 6 Audits and Measured Local Performance

The approved Phase 6 validation report (`backend/reports/phase6/validation_report.md`, published in Phase 6 validation commit `9535af6c63a0d5b12989d1ae54f511a489a28507`, `59` tests passing prior to Phase 7 additions; validating the Phase 5 dashboard baseline `7160d02`) verified:
- **Scoped static security and PII audit checks:** Within the Phase 6 automated checks, inspection found `0` secret-pattern hits across `31` inspected code and report files, `0` occurrences of the listed disallowed export/map calls (`to_csv(`, `download_button(`, `st.map(`, `scatter_geo(`, `scatter_mapbox(`, `choropleth(`) in `frontend/`, and `0` customer values in report CSVs.
- **Measured local timings (single run, `time.perf_counter()`):** Raw CSV load `1.885s`, in-memory cleaning `5.502s`, cleaned CSV load `1.530s`, full Phase 4 KPI engine `2.550s`, average filtered KPI bundle recalculation `0.547s`, headless Streamlit startup to `/_stcore/health` `200 ok` in `9.706s`.

### 14.3 Post-Deployment Defect Resolution & Visual Inspection Note

Following initial deployment on Streamlit Community Cloud, live screenshots surfaced three UI/CSS issues that were traced and resolved sequentially in Git:
1. Dark sidebar/dropdown mismatch & bright red Streamlit default tags (resolved in `5bc1f92` via `.streamlit/config.toml` and `theme_manager.py`).
2. CSS specificity clash on hero `<h1>` and selected multiselect tags (`d34a1ad`).
3. Blank-line / 4-space-indent CommonMark break inside `render_kpi_card()` when `icon=None` on the four Cohort Summary cards (resolved in `4edcd9c` via `_compact_html()`).

**Validation Transparency Note:** Automated checks verify HTML structure, CSS balance, Plotly JSON specs, DataFrame `Styler` output, and `AppTest` rendering cleanly, but live rendered browser screenshots after commit `4edcd9c` were not captured from this CLI environment because Chrome DevTools remote debugging was unavailable. Confirming the deployed commit SHA inside Streamlit Community Cloud's *Manage app* panel remains a recommended final operational check.

---

## 15. Deployment

| Deployment Attribute | Verified Configuration |
| --- | --- |
| Hosting Platform | **Streamlit Community Cloud** |
| GitHub Repository | https://github.com/nitin25J/Delivery-performance-delay-risk-logistics-analysis |
| Tracked Branch | `main` |
| Latest Verified GitHub Source Commit | `4edcd9c4b54d5643e35122e2d0f2c88cc5f1331c` |
| Active Streamlit Cloud Deployment SHA | *Not independently captured in this report* *(confirm in Streamlit Cloud Manage app panel)* |
| Application Entrypoint | `frontend/app.py` (working directory: repository root) |
| Live Public URL | https://delivery-logistics-dashboard.streamlit.app/ |
| Python Runtime | `3.12` recommended in Phase 7 audit; Python `3.14` observed on Streamlit Cloud deployment |
| Secrets Required | **None** *(public CC BY 4.0 dataset requires no authentication)* |
| Public Dataset Host | Hugging Face Hub — https://huggingface.co/datasets/Nitin25j/delivery-performance-logistics-public-data |
| Direct Download URL | https://huggingface.co/datasets/Nitin25j/delivery-performance-logistics-public-data/resolve/main/cleaned_logistics_public.csv |
| Anonymous Verification | HTTP `200` (`us.aws.cdn.hf.co`), `text/csv; charset=utf-8`, `15,882,806` bytes, SHA-256 `DF9A6994...E225E5`, `180,519 × 10`, `0` nulls, `17.634s` |
| Data-Loading Strategy | Local-first (`dataset/processed/cleaned_logistics.csv`) → `PUBLIC_DATASET_URL` env override → `DEFAULT_PUBLIC_DATASET_URL` (`@st.cache_data(max_entries=1)`, `timeout=30`) |
| Production Dependencies | `streamlit`, `pandas`, `numpy`, `plotly`, `matplotlib`, `seaborn` (`matplotlib`/`seaborn` imported transitively via `backend.src.eda`; `huggingface_hub` excluded from `requirements.txt`; `openpyxl` and `pytest` remain listed for dev/test compatibility) |
| Git Exclusion | `.gitignore` blocks `*.csv`, `dataset/raw/*`, `dataset/processed/*`, `.env`, and `.streamlit/secrets.toml` |

---

## 16. Key Findings and Business Implications

Careful separation between **observed empirical findings** (measured in the dataset) and **suggested operational investigations** (hypotheses for real-world logistics teams, *not* claimed savings) is essential.

### 16.1 Observed Findings vs. Suggested Investigations

| Observed Finding (Verified Data) | Operational Implication / Suggested Investigation *(Not Measured Savings)* |
| --- | --- |
| `57.49%` (`34,199 / 59,491`) of `COMPLETE` non-canceled records exceed scheduled duration (`avg +1.5969 d`; signed mean `+0.5623 d`). | Track **both** delay frequency and conditional positive delay (KPI-2) alongside OTD so early arrivals never conceal multi-day overruns in executive reviews. |
| **Second Class** carries the lowest Efficiency Index (`51.3213`) and largest absolute delay burden (`22,694` days, avg `2.44 d`), whereas **First Class** has a `100.00%` delay rate capped at `1.0` day (`SMEI = 75.00`). | Audit whether promised transit windows for *First Class* (`1` d) and *Second Class* (`2` d) align with realistic carrier transit times; investigate *Second Class* multi-day tails first if reducing total delay days is the goal. |
| **Standard Class** accounts for `59.45%` of the primary eligible cohort (`35,365 / 59,491`) with the lowest delay rate (`39.83%`) and is the *only* mode with early deliveries (`39.97%`). | Evaluate whether buffer allocation practices in *Standard Class* (`4`-day schedule) explain its stability—recognizing causation cannot be proven from descriptive fields alone. |
| Regional delay indices span `94.33–106.14`; *Western Europe* (`8,485` delay d) and *Central America* (`8,369` delay d) generate `30.86%` of total primary delay days, while *South of USA* posts the highest rate (`61.01%`, `1,301` delay d). | Pair relative indices (KPI-5) with eligible volume (`n`) and total delay days to distinguish high-volume impact hubs from smaller territories. |
| `7,754` canceled records (`4.30%`, `52.39%` `SUSPECTED_FRAUD`) all carry `Late_delivery_risk = 0` even when `4,423` show `duration_diff > 0`. | Maintain separate tracking of cancellation/fraud exposure and exclude canceled records from delivery KPIs so risk rules do not distort delivery diagnostics. |
| Market (`55.50%–59.01%`) and customer-segment (`57.14%–57.66%`) delay rates are tightly clustered. | Avoid allocating corrective effort strictly by customer tier without first checking shipping-mode mix within each tier. |

No actual cost reductions, SLA penalty savings, carrier renegotiations, or operational improvements were implemented or measured within this project; all operational implications above represent evidence-informed starting points for investigation on verified internal company data.

---

## 17. Limitations

1. **No Verified Shipment or Order Identifier:** None of `Shipment ID`, `Order ID`, `Tracking ID`, `Tracking Number`, or `Order Item ID` exist in the `45`-column cleaned dataset (`Customer Id` averages `8.74` records/ID). Results are strictly **record-level**, not unique shipment counts or shipment-level SLA compliance.
2. **No Usable Date/Timestamp Columns:** Calendar order, ship, and delivery dates are absent from the local source dataset, preventing trend analysis, seasonality detection, disruption-window analysis, or forecasting.
3. **Excluded Geographical Coordinates:** `Latitude` and `Longitude` exhibit documented US/Puerto Rico sign/geocoding anomalies (`105` `Longitude > 0`, `9` `Latitude < 0`) and unverified semantics; no coordinate maps were generated.
4. **Redundant Source Risk Flag:** `Late_delivery_risk` matches `duration_diff > 0` identically across all non-canceled records (`0` conflicts) and equals `0` on all `7,754` canceled records (`4,423` conflicts). It is **not** an independent predictive model or forward-looking probability.
5. **Lifecycle Cohort Exclusions:** Restricting primary KPIs to `COMPLETE` non-canceled records (`59,491`, `32.96%`) excludes `113,274` non-`COMPLETE` non-canceled rows (including `CLOSED`, `19,616`) and `7,754` canceled rows. While reference-cohort KPIs are reported for transparency, business interpretations depend on the chosen lifecycle definition.
6. **Project-Defined Indices (KPI-4 and KPI-5):** Neither the Shipping Mode Efficiency Index nor the Regional Delay Index is an externally standardized industry benchmark (such as SCOR® metrics); both are descriptive comparative constructs whose values depend on the active cohort's `global_max_positive_delay_days` and overall delayed rate.
7. **Dataset Provenance vs. Internship Context:** Findings describe the public DataCo research dataset (published 2019), **not** verified operational records of APL Logistics (KWE Group) or current post-2019 supply chain conditions.
8. **Discrete Integer Durations and Descriptive Scope:** Integer day differences mask intra-day variance (hours/minutes), and observational associations do not establish causal drivers.
9. **Environment & Visual QA Notes:** `openpyxl` is listed in `requirements.txt` but unused by CSV workflows; `matplotlib`/`seaborn` remain runtime dependencies due to top-level imports in `backend.src.eda`; rendered screenshots of commit `4edcd9c` on Streamlit Community Cloud were not captured automatically from the local CLI environment.

---

## 18. Conclusion

This project delivered a complete, reproducible, and publicly deployed logistics analytics platform covering data ingestion, deterministic cleaning, exploratory analysis, formal KPI engineering, automated testing, cloud deployment, and academic documentation. Working across `180,519` verified DataCo-derived supply chain records, the system demonstrates the value of disciplined cohort definition, explicit denominator transparency, provenance auditing, and data minimization.

Empirically, within the primary `COMPLETE` non-canceled cohort (`59,491` records), **`42.5140%`** met or beat scheduled shipping duration and **`57.4860%`** exceeded schedule by an average of **`1.5969` days** (median `1.0`, max `4.0`). Observed performance differences are largest across shipping modes, while market and customer-segment results remain comparatively similar (without implying causality): *Second Class* bears the lowest efficiency index (`51.3213`) and highest total delay burden (`22,694` days), *First Class* experiences a `100.00%` 1-day overrun (`75.0000`), *Same Day* achieves the top index (`88.1163`), and *Standard Class* accounts for `59.45%` of the primary eligible cohort (`35,365 / 59,491`) with the lowest delay rate (`39.83%`, `85.0778`). By pairing a `78`-test validated codebase with a dual-theme Streamlit Community Cloud dashboard backed by privacy-minimized public dataset hosting (with identified customer fields removed) on Hugging Face Hub under CC BY 4.0, the project provides an auditable, privacy-respecting foundation for global supply chain performance analysis.

---

## 19. Future Scope

The following realistic extensions fall outside the current project scope and were **not** implemented in Phases 1–8:

1. **Verified Shipment- and Order-Level Identifiers:** Integrating unique `Shipment ID`, `Order ID`, and `Order Item ID` keys to enable true multi-item bundling analysis and shipment-level SLA reporting.
2. **Recent Operational Data Integration:** Replacing static 2019 research data with live or current-period enterprise transportation management system (TMS) / ERP extracts.
3. **Time-Series & Seasonality Monitoring:** Introducing validated order, dispatch, and delivery timestamps to enable monthly trends, peak-season monitoring, day-of-week effects, and rolling control charts.
4. **Validated Geospatial Analytics:** Geocoding verified origin/destination hubs and port-to-door lanes so lane-level network maps and corridor bottleneck diagnostics become reliable.
5. **Independent Predictive Delay Modeling:** Developing supervised machine-learning models (e.g., gradient boosting or calibrated survival models) using **strictly pre-dispatch independent features**—eliminating leakage from realized shipping duration—to predict genuine forward-looking delay probabilities (Baryannis, Validi, Dani, & Antoniou, 2019).
6. **Lightweight Dependency Decoupling & Automated Browser QA:** Lazy-importing `matplotlib`/`seaborn` inside `eda.py` to shrink Streamlit Cloud runtime dependencies, pinning production/dev requirement files, and integrating headless Playwright screenshot checks in CI.

---

## 20. References

Baryannis, G., Validi, S., Dani, S., & Antoniou, G. (2019). Supply chain risk management and artificial intelligence: state of the art and future research directions. *International Journal of Production Research*, 57(7), 2179–2202. https://doi.org/10.1080/00207543.2018.1530476

Beamon, B. M. (1999). Measuring supply chain performance. *International Journal of Operations & Production Management*, 19(3), 275–292. https://doi.org/10.1108/01443579910249714

Christopher, M. (2016). *Logistics & Supply Chain Management* (5th ed.). Pearson.

Constante, F., Silva, F., & Pereira, A. (2019). *DataCo SMART SUPPLY CHAIN FOR BIG DATA ANALYSIS* (Version 5) [Dataset]. Mendeley Data. https://doi.org/10.17632/8gx2fvg2k6.5

Creative Commons. (n.d.). *Attribution 4.0 International (CC BY 4.0)*. https://creativecommons.org/licenses/by/4.0/

Gunasekaran, A., Patel, C., & McGaughey, R. E. (2004). A framework for supply chain performance measurement. *International Journal of Production Economics*, 87(3), 333–347. https://doi.org/10.1016/j.ijpe.2003.08.003

Harris, C. R., Millman, K. J., van der Walt, S. J., Gommers, R., Virtanen, P., Cournapeau, D., Wieser, E., Taylor, J., Berg, S., Smith, N. J., Kern, R., Picus, M., Hoyer, S., van Kerkwijk, M. H., Brett, M., Haldane, A., del Río, J. F., Wiebe, M., Peterson, P., . . . Oliphant, T. E. (2020). Array programming with NumPy. *Nature*, 585(7825), 357–362. https://doi.org/10.1038/s41586-020-2649-2

Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science & Engineering*, 9(3), 90–95. https://doi.org/10.1109/MCSE.2007.55

McKinney, W. (2010). Data structures for statistical computing in Python. In *Proceedings of the 9th Python in Science Conference* (pp. 56–61). https://doi.org/10.25080/Majora-92bf1922-00a

Plotly Technologies Inc. (n.d.). *Plotly Open Source Graphing Library for Python*. https://plotly.com/python/

Shepherd, C., & Günter, H. (2006). Measuring supply chain performance: current research and future directions. *International Journal of Productivity and Performance Management*, 55(3/4), 242–258. https://doi.org/10.1108/17410400610653219

Streamlit Inc. (n.d.). *Streamlit Documentation*. https://docs.streamlit.io/

Tukey, J. W. (1977). *Exploratory Data Analysis*. Addison-Wesley Publishing Company.

Waskom, M. L. (2021). seaborn: statistical data visualization. *Journal of Open Source Software*, 6(60), 3021. https://doi.org/10.21105/joss.03021

# Phase 7 — Independent Source-Provenance Verification Report

- **Project:** Delivery Performance, Delay Risk, and Logistics Efficiency Analysis in Global Supply Chain Operations
- **Developer:** Nitin
- **Verification Date:** 2026-12-26
- **Provenance Verdict:** **VERIFIED — EXACT 40-COLUMN MULTISET MATCH TO OFFICIAL MENDELEY DATA V5 (CC BY 4.0)**
  *(Rows are re-ordered ascending by `Customer Id`, `13` columns dropped, and monetary floats rounded to `2` decimals.)*

---

## 1. Official Source Information

Retrieved directly from the official Mendeley Data V5 public API (`https://data.mendeley.com/public-api/datasets/8gx2fvg2k6?version=5`):

| Field | Official Value |
| --- | --- |
| Title | `DataCo SMART SUPPLY CHAIN FOR BIG DATA ANALYSIS` |
| DOI | `10.17632/8gx2fvg2k6.5` |
| URL | https://data.mendeley.com/datasets/8gx2fvg2k6/5 |
| Version | `5` (published `2019-03-12T23:03:15.232Z`) |
| Authors / Contributors | Fabian Constante, Fernando Silva, António Pereira (Instituto Politécnico de Leiria) |
| Official File | `DataCoSupplyChainDataset.csv` |
| Official Size | `95,910,149` bytes |
| Official SHA-256 | `fa6d022ed437155e1a2f0378710602848703c8a7f203f7ff5d77805bf8480aa6` |

## 2. License Details

Official `data_licence` returned by Mendeley Data V5 API:

- **Short Name:** `CC BY 4.0`
- **Full Name:** Creative Commons Attribution 4.0 International
- **License URL:** `http://creativecommons.org/licenses/by/4.0`
- **Terms:** *"You can share, copy and modify this dataset so long as you give appropriate credit, provide a link to the CC BY license, and indicate if changes were made, but you may not do so in a way that suggests the rights holder has endorsed you or your use of the dataset. Note that further permission may be required for any content within the dataset that is identified as belonging to a third party."*

## 3. Download Checksum & Integrity

The official `DataCoSupplyChainDataset.csv` was downloaded into an isolated scratch directory **outside** the project repository (no project datasets overwritten):

| File | Bytes | Encoding | Shape | SHA-256 |
| --- | ---: | --- | --- | --- |
| Official `DataCoSupplyChainDataset.csv` *(scratch)* | `95,910,149` | `cp1252` *(UTF-8 fails at byte `1709`)* | `180,519 × 53` | `fa6d022ed437155e1a2f0378710602848703c8a7f203f7ff5d77805bf8480aa6` (**exact Mendeley match**) |
| Local `dataset/raw/APL_Logistics.csv` *(untouched)* | `62,500,190` | `cp1252` | `180,519 × 40` | `F0EB8308BBF8B80DF166CC3828B1EFB12956AC08BE0E99F71C8DDF811664F685` (**unchanged**) |
| Local `dataset/processed/cleaned_logistics.csv` *(untouched)* | `65,590,892` | `utf-8` | `180,519 × 45` | `31C6BA2D2CC7D12F8C071B96D9C0771470AE63CDBFBDAA8E1C8ABD06D623FC59` (**unchanged**) |
| Local `dataset/public/cleaned_logistics_public.csv` *(untouched)* | `15,882,806` | `utf-8` | `180,519 × 10` | `DF9A69948ADD6F95E92DB55ED85D64ACD829DFF9261F5FDCD5ADD63919E225E5` (**unchanged**) |

## 4. Column Mapping (`53` Official → `40` Local Raw → `10` Public)

- **Exact matching column names (`local` vs `official`):** **`40 / 40`**
- **Relative column order identical:** **`True`**
- **Renamed columns:** **`0`**
- **Extra columns in local not present in official:** **`0`**
- **Columns in official absent from `APL_Logistics.csv` (`13`):**
  - `Customer Email`
  - `Customer Password`
  - `order date (DateOrders)`
  - `Order Id`
  - `Order Item Cardprod Id`
  - `Order Item Id`
  - `Order Zipcode`
  - `Product Card Id`
  - `Product Category Id`
  - `Product Description`
  - `Product Image`
  - `Product Status`
  - `shipping date (DateOrders)`

## 5. Row-Level Comparison Results

| Comparison | Result |
| --- | --- |
| Row count | `180,519` (official) vs `180,519` (local raw) — **exact match** |
| Direct file-order comparison (40 cols) | Differs on all 40 columns **strictly due to row ordering**: `local_df["Customer Id"].is_monotonic_increasing == True` (`1, 2, 2, ...`), whereas official starts with `Customer Id` `20755, 19492, 19491, ...` |
| **Sorted 10-column multiset (official raw vs local raw)** | **`0` differing rows out of `180,519` across all 10 retained columns** |
| **Sorted 10-column multiset (official whitespace-normalized vs `cleaned_logistics_public.csv`)** | **`0` differing rows out of `180,519` across all 10 retained columns** |
| **Sorted 40-column row-hash multiset (monetary floats rounded 2dp, lat/lon 6dp)** | **`0` differing row hashes out of `180,519` (`True`)** |
| Float precision explanation | Official Mendeley V5 retains IEEE-754 single-precision tails (max diff vs 2dp: `5.9e-5` on `Benefit per order` / `Order Profit Per Order`, `2.44e-5` on `Sales per customer` / `Order Item Total`); unique value counts match identically across all 10 float columns |

### Phase 4 KPI Parity Check (Calculated Directly on Official Mendeley V5 10-Column Derivative)

| Metric | Official Mendeley V5 Derivative | Existing Project Baseline | Status |
| --- | ---: | ---: | --- |
| Primary eligible cohort | `59,491` | `59,491` | EXACT MATCH |
| On-Time Delivery Rate | `42.5140%` | `42.5140%` | EXACT MATCH |
| Delayed record rate | `57.4860%` | `57.4860%` | EXACT MATCH |
| Average positive delay | `1.5969 days` | `1.5969 days` | EXACT MATCH |
| Late-delivery risk ratio | `57.4860%` | `57.4860%` | EXACT MATCH |
| Shipping Mode Efficiency Index | `51.3213–88.1163` | `51.3213–88.1163` | EXACT MATCH |
| Regional Delay Index | `94.3260–106.1378` | `94.3260–106.1378` | EXACT MATCH |

## 6. Provenance Conclusion

**Category A (Exact Multiset Equivalence — with documented row ordering & 2dp float rounding):**

Independent cryptographic download and full 40-column row-hash multiset verification establish beyond reasonable doubt that `dataset/raw/APL_Logistics.csv` is a **subsetted, Customer-Id-sorted, 2-decimal-rounded copy of the official Mendeley Data V5 `DataCoSupplyChainDataset.csv`** (`doi: 10.17632/8gx2fvg2k6.5`), and that our sanitized 10-column `cleaned_logistics_public.csv` is row-set identical (`0 / 180,519` differences) to the whitespace-normalized 10-column derivative extracted directly from the official CC BY 4.0 release.

*(It should **not** be described as data collected by APL Logistics; the filename reflects the internship project packaging.)*

## 7. Public Redistribution Support & Remaining Requirements

- **Is public redistribution supported by the evidence?** **YES**, under **CC BY 4.0** (`http://creativecommons.org/licenses/by/4.0`).
- **Required compliance when publishing to a Public Hugging Face Dataset repository:**
  1. Credit original authors: **Fabian Constante, Fernando Silva, and António Pereira (2019)**, *DataCo SMART SUPPLY CHAIN FOR BIG DATA ANALYSIS*, Mendeley Data, V5, `doi: 10.17632/8gx2fvg2k6.5`.
  2. Link to the official source (`https://data.mendeley.com/datasets/8gx2fvg2k6/5`) and license (`http://creativecommons.org/licenses/by/4.0`).
  3. Clearly state modifications made (removal of 43 columns relative to the official 53-column release — including all direct customer-identifying fields, emails, passwords, streets, ZIP codes, IDs, coordinates, and dates — plus whitespace normalization and UTF-8 re-encoding).
  4. Do **not** imply endorsement by the original authors or claim the dataset was collected by APL Logistics.
  5. Note that any third-party trademark/brand names (not present in the 10-column public derivative, which excludes `Product Name`) are unaffected.

## 8. Actions Not Taken (Stop Gate)

Per Phase 7 instructions:
- No Hugging Face packages installed.
- No Hugging Face repository created or uploaded.
- No credentials requested or created.
- No changes made to raw, cleaned, or public datasets, Phase 1–6 code/reports, or `DEFAULT_PUBLIC_DATASET_URL`.
- No Git commit, push, or deployment performed.

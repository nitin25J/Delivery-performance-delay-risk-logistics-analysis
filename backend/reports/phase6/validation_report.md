# Phase 6 — Comprehensive Testing & Validation Report

**Project:** Delivery Performance, Delay Risk, and Logistics Efficiency Analysis in Global Supply Chain Operations  
**Developer:** Nitin  
**Repository:** https://github.com/nitin25J/Delivery-performance-delay-risk-logistics-analysis  
**Validated Baseline Commit:** `7160d024416257cde42a53faffdf5aead3b5e8dd` (`main`, Phase 5)  
**Validation Date:** 2026-12-26  
**Final Validation Status:** **PASS** (zero failed tests, zero production defects detected; one optional environment package note documented below)

---

## 1. Executive Validation Summary

All end-to-end Phase 6 validations across dataset integrity, cleaning reproducibility, Phase 3 EDA methodology, Phase 4 KPI regression, all five Streamlit dashboard pages, shared sidebar filters, edge cases, privacy/security safeguards, and live server health passed with zero failures:

- **Automated pytest suite:** `59 passed, 0 failed` (`54.08s`) — includes `54` existing tests plus `5` new Phase 6 real-dataset and cross-page regression tests.
- **Python syntax (`py_compile`):** `20` Python files compiled cleanly (`0.173s`).
- **Dataset integrity & reproducibility:** Raw CSV SHA-256 matched exactly; fresh in-memory cleaning reproduced all `45` columns and `180,519` rows of `cleaned_logistics.csv` with `0` differing columns.
- **Phase 4 KPI regression:** All `7` approved reference metrics matched exactly (`0` discrepancies).
- **Dashboard `AppTest` checks:** All `6` entry scripts (`app.py` + `5` pages) rendered with `0` exceptions, `0` errors, and `0` warnings.
- **Live server check:** `streamlit run frontend/app.py --server.headless=true` passed `/_stcore/health` (`ok`) in `9.706s`.
- **Privacy & security audit:** `0` secret hits, `0` disallowed raw export/map calls in `frontend/`, `0` PII values in reports.

Only one minor formatting cleanup was made to an existing file: removing an extra trailing blank line at EOF in `backend/tests/test_dashboard.py` (verified via `git diff --check`, exit code `0`).

---

## 2. Environment & Test Methodology

### Runtime Environment

| Component | Version / Value |
| --- | --- |
| OS | `Windows-11-10.0.26300-SP0` |
| Python | `3.14.0` |
| `streamlit` | `1.67.0` |
| `pandas` | `3.0.1` |
| `numpy` | `2.4.3` |
| `plotly` | `7.1.0` |
| `matplotlib` | `3.10.8` |
| `seaborn` | `0.13.2` |
| `pytest` | `9.1.1` |
| `openpyxl` | **Not installed** in active environment (listed in `requirements.txt`; not imported by current codebase) |

### Methodology

- Executed `pytest` against `backend/tests` (`pytest.ini` sets `pythonpath = .` and `testpaths = backend/tests`).
- Ran read-only Python integrity, reproducibility, reconciliation, denominator, and timing scripts using `time.perf_counter()` against the real local raw and cleaned datasets without modifying either file.
- Executed Streamlit `AppTest.from_file(...)` across `frontend/app.py` and all five pages covering unfiltered renders, single filters, combined filters, reset button, empty filter state, `LOW_VOLUME` regional warning, the real zero-delay segment regression (`Central Africa` + `Same Day` → `Home Office`), and cross-page filter persistence.
- Probed a live headless Streamlit server (`/_stcore/health`) started and stopped cleanly inside the same shell command.

---

## 3. Dataset Integrity Results

| Check | Expected | Actual | Status |
| --- | --- | --- | --- |
| Raw dataset shape | `180,519 × 40` | `180,519 × 40` | PASS |
| Raw dataset encoding | `cp1252` (auto-fallback) | `cp1252` | PASS |
| Raw dataset SHA-256 | `F0EB8308...64F685` | `F0EB8308BBF8B80DF166CC3828B1EFB12956AC08BE0E99F71C8DDF811664F685` | PASS |
| Raw exact duplicate rows | `0` | `0` | PASS |
| Cleaned dataset shape | `180,519 × 45` | `180,519 × 45` | PASS |
| Cleaned dataset encoding | `utf-8` | `utf-8` | PASS |
| Cleaned dataset SHA-256 | *(recorded)* | `31C6BA2D2CC7D12F8C071B96D9C0771470AE63CDBFBDAA8E1C8ABD06D623FC59` | INFO |
| Cleaned missing cells | `0` | `0` | PASS |
| `Customer Zipcode` dtype & length | `string`, all len `5` | `string`, `{5: 180519}` | PASS |
| Cleaning pipeline reproducibility | `0` differing columns | `cols_match=True, rows_match=True, diff_cols=[]` | PASS |

Verified helper flag counts inside `dataset/processed/cleaned_logistics.csv`:

- `customer_address_repaired`: `3`
- `missing_customer_lname`: `8`
- `is_canceled_shipment`: `7,754`
- `canceled_late_duration_flag`: `4,423`
- `shipping_days_diff` exact formula match (`real - scheduled`): `True`

---

## 4. Data-Cleaning & EDA Validation

- **Unit tests passed:** `test_data_loader.py` (`6`), `test_data_cleaning.py` (`10`), `test_eda.py` (`19`).
- **Coverage confirmed:** Encoding fallback (`utf-8` → `cp1252` → `latin-1`), missing-file exception, safe-save guard refusing to overwrite raw CSV, whitespace normalization, zero-padded ZIP formatting, shifted-address repair without inventing streets, missing last name filled with `"Unknown"`, duplicate detection, delivery validation flags without overwriting `Late_delivery_risk`, strict unit-of-observation classification (`shipment` / `order` / `order item` / `record`, rejecting null/blank/non-unique IDs), and explicit missing/invalid `Late_delivery_risk` validation.
- **Methodology compliance:**
  - Canceled records remain separated from non-canceled/primary delivery metrics.
  - No time-series plotting or `date_input` filters exist in `backend/src/eda.py` or `frontend/`.
  - No geographical maps using unverified `Latitude`/`Longitude` coordinates exist anywhere in `frontend/`.
  - EDA outputs contain aggregate summaries only.

---

## 5. Phase 4 KPI Regression Results (Full Dataset)

Primary cohort: `Order Status == "COMPLETE"` AND `Delivery Status != "Shipping canceled"` with finite numeric actual and scheduled durations. All figures reflect **record-level** indicators (no verified unique Shipment ID or Order ID exists).

| Metric | Approved Baseline | Computed Value | Status |
| --- | --- | --- | --- |
| Primary eligible cohort | `59,491` | `59,491` | PASS |
| Non-canceled reference cohort | `172,765` | `172,765` | PASS |
| Canceled records | `7,754` | `7,754` | PASS |
| Invalid duration rows excluded | `0` | `0` | PASS |
| On-Time Delivery Rate (Early + Exact On Time) | `42.5140%` | `42.5140%` (`25,292 / 59,491`; Early `23.7616%`, Exact `18.7524%`) | PASS |
| Delayed record rate | `57.4860%` | `57.4860%` (`34,199 / 59,491`) | PASS |
| Average positive delay | `1.5969 days` | `1.5969 days` (median `1.0`, max `4.0`, signed mean `0.5623`) | PASS |
| Late-delivery risk ratio (source flag) | `57.4860%` | `57.4860%` (`34,199 / 59,491`; `0` disagreements) | PASS |
| Shipping Mode Efficiency Index range | `51.3213–88.1163` | `51.3213 to 88.1163` | PASS |
| Regional Delay Index range | `94.3260–106.1378` | `94.3260 to 106.1378` (`0` `LOW_VOLUME` unfiltered) | PASS |

Additional audits passed:

- Reconciliation table sums: `record_count = 180,519`, `primary_eligible_record_count = 59,491`, `invalid_duration_excluded_count = 0`.
- Shipping-mode cancellation % denominators verified against `total_mode_records` (`PASS`).
- All four grouped KPI tables (`shipping_mode`, `regional`, `market`, `customer_segment`) sum exactly to `59,491` eligible and `34,199` delayed records (`PASS`).
- `Late_delivery_risk` explicitly documented as a source-supplied flag, not an independent predictive model.

---

## 6. Dashboard Page-by-Page Results (`AppTest`)

| Script | Status | Exceptions | Errors | Warnings | Charts | Tables | Load Time |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `frontend/app.py` | PASS | `0` | `0` | `0` | `0` | `0` | `11.015s` *(cold cache)* |
| `frontend/pages/1_Delivery_Overview.py` | PASS | `0` | `0` | `0` | `3` | `1` | `4.758s` |
| `frontend/pages/2_Delay_Risk_Analysis.py` | PASS | `0` | `0` | `0` | `5` | `1` | `4.045s` |
| `frontend/pages/3_Shipping_Mode_Comparison.py` | PASS | `0` | `0` | `0` | `4` | `1` | `3.912s` |
| `frontend/pages/4_Regional_Analysis.py` | PASS | `0` | `0` | `0` | `2` | `1` | `3.576s` |
| `frontend/pages/5_Customer_Segment_Analysis.py` | PASS | `0` | `0` | `0` | `4` | `1` | `3.768s` |

All tables display aggregate data only (`ensure_no_pii_columns` enforced across all pages).

---

## 7. Filter & Edge-Case Results

| Scenario | Result | Observed Evidence |
| --- | --- | --- |
| Single filter: `Market = ['Europe']` | PASS | `exceptions=0, errors=0` (`0.893s`) |
| Single filter: `Order Region = ['Western Europe']` | PASS | `exceptions=0, errors=0` (`0.547s`) |
| Single filter: `Shipping Mode = ['First Class']` | PASS | `exceptions=0, errors=0` (`0.815s`) |
| Single filter: `Customer Segment = ['Consumer']` | PASS | `exceptions=0, errors=0` (`1.722s`) |
| Combined filters + `Reset All Filters` button | PASS | `combined_ok=True, reset_ok=True` (restored all `5` markets & `4` modes) |
| Filter persistence (`Page 1` → `Page 3`) | PASS | `Market=['USCA']` persisted across navigation (`exceptions=0, errors=0`) |
| Empty filter (`Market = []`) | PASS | Graceful empty-state box displayed (`info_boxes=1, exceptions=0, errors=0`) |
| `LOW_VOLUME` warning (`Central Asia` + `Same Day`, Page 4) | PASS | `warning_present=True, exceptions=0, errors=0` |
| Real zero-delay regression (`Central Africa` + `Same Day`, Page 5 → `Home Office`: `eligible=5, delayed=0, avg=NaN`) | PASS | Chart spec contains `"No delayed records"` (`True`) and does **not** contain `"avg 0.00d"` (`False`); `exceptions=0, errors=0` |
| Bidirectional canceled disagreement audit (`(duration_diff > 0) != (Late_delivery_risk == 1)`) | PASS | Covered by `test_canceled_disagreement_formula_covers_both_directions` |
| 4-page navigation roundtrip | PASS | `exceptions=0, errors=0` (`11.815s`) |

---

## 8. Privacy & Security Audit

- **Secret scan (`31` code & report files):** `0` hits (`[]`).
- **Frontend raw export / coordinate map scan:** `0` occurrences of `to_csv(`, `download_button(`, `st.map(`, `scatter_geo(`, `scatter_mapbox(`, or `choropleth(` (`[]`).
- **Report CSV PII scan:** `0` customer names, addresses, emails, ZIP values, or IDs found. Three column-*name* metadata strings (`Customer Lname`, `Customer Street`, `Customer Zipcode`) appear strictly as cleaning-action labels inside `backend/reports/phase2/data_quality_report.csv` (no customer values); all EDA and Phase 4 CSVs had `0` hits even for column names.
- **Markdown / text report leading-zero ZIP scan:** `0` hits (`[]`).
- **Git exclusion rules (`git check-ignore -v`):**
  - `dataset/raw/APL_Logistics.csv` → ignored (`.gitignore:5:dataset/raw/*`)
  - `dataset/processed/cleaned_logistics.csv` → ignored (`.gitignore:6:dataset/processed/*`)
  - `.env` → ignored (`.gitignore:17:.env`)
- **No raw dataset or processed dataset staged for Git.**

---

## 9. Performance Measurements

Measured directly in the active Windows 11 / Python 3.14.0 environment using `time.perf_counter()` (PowerShell `Stopwatch` for live server probe):

| Operation | Measured Time |
| --- | ---: |
| `py_compile` (`20` Python files) | `0.173s` |
| Raw CSV load (`180,519 × 40`, `cp1252`) | `1.885s` |
| In-memory cleaning pipeline (`clean_logistics_data`) | `5.502s` |
| Cleaned CSV load (`180,519 × 45`, `utf-8`, `Customer Zipcode: string`) | `1.530s` |
| Phase 4 KPI engine (`cohorts + reconciliation + 3 KPIs + 4 group tables`) | `2.550s` |
| 5 sequential filter + KPI bundle recalculations | `2.734s` (`0.547s` avg) |
| Live headless Streamlit server startup to `/_stcore/health` `200 ok` | `9.706s` |
| Full pytest suite (`59` tests, including real-dataset & AppTest regressions) | `54.08s` |
| 4-page `AppTest` navigation roundtrip | `11.815s` |

*(Measurements are descriptive observations from one local run; no arbitrary thresholds are invented.)*

---

## 10. Failed Tests, Known Limitations & Unresolved Issues

- **Failed tests:** `0` (`59 passed, 0 failed`).
- **Production defects detected:** None.
- **Environment note:** `openpyxl` is listed in `requirements.txt` but is not installed in the active Python 3.14.0 environment. Current modules do not require it for CSV-based execution; install via `pip install -r requirements.txt` if Excel support is later needed.
- **Known dataset limitations (documented across Phases 2–5, unchanged):**
  - No verified unique `Shipment ID`, `Order ID`, or `Order Item ID` exists (record-level analysis only).
  - No usable order/shipping/delivery date columns exist (no time-series analysis).
  - `Latitude`/`Longitude` contain documented US/PR geocoding anomalies and are excluded from mapping.
  - `Late_delivery_risk` is a source-supplied flag identical to `duration_diff > 0` on non-canceled records (`4,423` canceled rows retain `duration_diff > 0` with `Late_delivery_risk == 0`).
  - `KPI-4` and `KPI-5` are project-defined comparative indices, not externally standardized industry benchmarks.

---

## 11. Final Validation Status

**PASS — Ready for Review.**  
All critical checks passed with zero failures, zero PII/security issues, exact Phase 4 KPI regression parity, and verified dataset integrity. Phase 1–5 production code and approved reports remain unmodified (aside from removing the extra trailing blank line in `backend/tests/test_dashboard.py`). No Git commit or push has been made, and Phase 7 has not been started.

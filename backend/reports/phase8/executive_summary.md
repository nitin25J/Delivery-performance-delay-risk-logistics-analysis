# Executive Summary

## Delivery Performance, Delay Risk, and Logistics Efficiency Analysis in Global Supply Chain Operations

- **Developer:** Nitin
- **Internship Context:** Unified Mentor — APL Logistics (KWE Group) *(context only; dataset provenance below)*
- **Live Dashboard:** https://delivery-logistics-dashboard.streamlit.app/
- **GitHub Repository:** https://github.com/nitin25J/Delivery-performance-delay-risk-logistics-analysis
- **Public Dataset:** https://huggingface.co/datasets/Nitin25j/delivery-performance-logistics-public-data
- **Baseline:** `main` @ `4edcd9c` | **Date:** December 26, 2026

---

## 1. Project Overview

This project delivers an end-to-end, interactive supply chain analytics solution designed to measure delivery reliability, quantify delay severity, compare shipping-mode efficiency, examine regional bottlenecks, and track cancellation exposure across global logistics records. Built in Python and deployed publicly on Streamlit Community Cloud, the platform turns `180,519` records from the public DataCo research dataset into transparent, executive-ready insights with both Light Mode and Dark Mode support.

> **Important Provenance Note:** While developed in the Unified Mentor — APL Logistics (KWE Group) internship context, cryptographic verification established that the analytical data is a derivative of the publicly licensed *DataCo SMART SUPPLY CHAIN FOR BIG DATA ANALYSIS* research dataset (Constante, Silva, & Pereira, 2019; Mendeley Data V5; DOI `10.17632/8gx2fvg2k6.5`; CC BY 4.0)—not operational records collected by APL Logistics.

## 2. Problem Statement

Logistics operations teams need clear visibility into not only *how often* deliveries run late, but also *how many days late* they arrive and *where* schedule overruns concentrate. Standard reporting often obscures those insights by averaging early and late deliveries together, mixing canceled or suspected-fraud orders into delivery metrics, treating unverified source risk flags as predictions, or ranking small-sample countries alongside major trade regions.

## 3. Main Objectives

1. Clean and validate the raw dataset without deleting valid records or altering original source data.
2. Perform rigorous exploratory analysis separating completed, non-canceled, and canceled records.
3. Build a reusable analytical engine calculating five clearly documented delivery and efficiency KPIs.
4. Deploy a polished, privacy-minimized, interactive dashboard comprising an executive landing page and five analytical pages accessible from any browser.
5. Validate every calculation, filter, theme, and privacy control with automated regression tests.

## 4. Dataset and Methodology

- **Source & Scope:** `180,519` supply chain records (`40` local raw columns, cleaned to `45` columns with zero missing cells and zero duplicate rows; `10` non-PII operational columns published under CC BY 4.0 for cloud hosting).
- **Unit of Observation:** Because no unique `Shipment ID` or `Order ID` exists in the dataset, every KPI represents a **record-level indicator**, not a verified unique physical shipment count.
- **Strict Cohort Separation:** Primary KPIs evaluate the **`COMPLETE` & non-canceled cohort (`59,491` records; `32.96%` of total)** so pending, closed, or canceled entries do not distort completed delivery rates. All non-canceled records (`172,765`) are tracked separately as a reference cohort, and canceled records (`7,754`; `4.30%`) are accounted for independently.

## 5. Five Core KPI Results (Primary Cohort: `59,491` Records)

| KPI | Result | Key Context |
| --- | ---: | --- |
| **KPI 1 — On-Time Delivery Rate** | **`42.5140%`** | `25,292 / 59,491` records arrived early (`23.76%`) or exact on time (`18.75%`); **`57.4860%`** (`34,199`) were delayed. |
| **KPI 2 — Average Positive Delivery Delay** | **`1.5969` days** | Conditional average among delayed records only (median `1.0` day, max `4.0` days). |
| **KPI 3 — Late Delivery Risk Ratio** | **`57.4860%`** | Matches duration-based delayed status with `0` disagreements inside non-canceled records *(source flag, not an AI prediction)*. |
| **KPI 4 — Shipping Mode Efficiency Index*** | **`51.3213–88.1163`** | Higher = lower normalized positive-delay burden (`0–100` scale): *Same Day* **`88.12`**, *Standard Class* **`85.08`**, *First Class* **`75.00`**, *Second Class* **`51.32`**. |
| **KPI 5 — Regional Delay Index*** | **`94.3260–106.1378`** | Benchmarked to cohort average (`100.0`): lowest *West Africa* (`94.33`), highest *South of USA* (`106.14`). |

*\*Project-defined comparative descriptive indices, not externally standardized industry benchmarks.*

## 6. Major Analytical Findings

- **More than half of completed records missed scheduled duration:** `57.49%` of eligible `COMPLETE` records (`34,199 / 59,491`) exceeded their scheduled days, closely matching the broader non-canceled reference cohort (`57.29%`).
- **Shipping modes exhibit the largest observed performance differences, while customer-segment results remain comparatively similar:**
  - **Second Class** carries the lowest efficiency (`51.32`) and largest total overrun burden (**`22,694` delay days**, averaging `2.44` days late).
  - **First Class** has a `100.00%` delay rate, yet every overrun is capped at exactly **`1.0` day** (`75.00` index).
  - **Same Day** leads efficiency (`88.12`) with bounded `1.0`-day delays affecting `47.53%` of eligible records.
  - **Standard Class** accounts for nearly three-fifths of the primary eligible cohort (`35,365` of `59,491` records; `59.45%`) with the lowest delay rate (`39.83%`) and is the **only** tier posting early deliveries (`39.97%`).
- **Regional rate vs. volume burden:** While *South of USA* has the highest relative delay rate (`61.01%`), high-volume regions *Western Europe* (`8,485` delay days) and *Central America* (`8,369` delay days) generate **`30.86%`** of all positive delay days.
- **Narrow market and customer-segment differences:** Markets range from `55.50%` (*LATAM*) to `59.01%` (*USCA*); customer segments sit within half a percentage point (`57.14%–57.66%`).
- **Cancellation & risk-flag nuance:** `7,754` records (`4.30%`, over half `SUSPECTED_FRAUD`) are canceled; all carry `Late_delivery_risk = 0` even when `4,423` show positive duration differences.

## 7. Interactive Dashboard Features

An executive landing page (`app.py`) introduces the project KPIs and links to five analytical pages sharing persistent sidebar filters (`Market`, `Order Region`, `Shipping Mode`, `Customer Segment`), dynamic recalculation, empty-state handling, and a **Light Mode / Dark Mode** theme switcher that preserves filters across navigation:

1. **Delivery Overview** — Executive KPIs, status distributions, actual vs. scheduled comparison, and cohort reconciliation.
2. **Delay Risk Analysis** — Delay-gap histogram, positive-delay magnitudes, and risk-flag consistency audit heatmaps.
3. **Shipping Mode Comparison** — Side-by-side delay rates, Efficiency Index, average overrun, and cancellation % per mode.
4. **Regional Analysis** — `Order Region` rankings, Delay Index vs. benchmark `100`, sortable table, and low-volume warnings.
5. **Customer Segment Analysis** — Segment duration breakdowns, Delay Index, total delay burden, and cancellation exposure.

## 8. Technology Stack

- **Data & Analytics:** Python, Pandas, NumPy
- **Visualization & Web App:** Plotly, Matplotlib, Seaborn, Streamlit
- **Quality & Deployment:** pytest (`78` automated tests), GitHub, Hugging Face Hub (public dataset), Streamlit Community Cloud

## 9. Deployment and Validation Status

- **Live Application:** Deployed on Streamlit Community Cloud at https://delivery-logistics-dashboard.streamlit.app/ with local-first loading and unauthenticated public Hugging Face CSV fallback (no secrets required). Latest verified GitHub source commit: `4edcd9c4b54d5643e35122e2d0f2c88cc5f1331c`; the active Streamlit Community Cloud deployment SHA was not independently captured in this report.
- **Automated Testing:** **`78 passed, 0 failed`** across unit tests, full-dataset KPI parity regressions, Light/Dark `AppTest` checks, cross-page persistence tests, HTML rendering checks, and privacy audits. *(Note: final visual confirmation on the live Streamlit Cloud app should be completed directly in a browser.)*

## 10. Business Significance

Although this analysis describes historical research data rather than measured savings for a live carrier, it illustrates practical analytical patterns for logistics managers: pairing delay **frequency** with **severity**, prioritizing high-volume delay corridors alongside high-rate pockets, aligning faster-tier schedules with realistic transit windows, and separating cancellations from delivery reliability metrics.

## 11. Key Limitations

- **No unique Shipment or Order ID** (record-level metrics only; cannot verify shipment-level SLA compliance).
- **No date/timestamp columns** (no time-series trends, seasonality, or forecasting).
- **No verified map coordinates** (`Latitude`/`Longitude` excluded due to geocoding anomalies).
- **Source risk flag is not predictive** (duplicates duration-based delay on non-canceled rows).
- **Historical public dataset** (DataCo 2019), not verified APL Logistics operational data.
- **KPI-4 and KPI-5** are project-defined descriptive indices, not industry standards.

## 12. Conclusion

This project transforms `180,519` supply chain records into a rigorously validated, privacy-conscious, and interactively accessible decision-support dashboard. By combining transparent KPI definitions, strict data-quality controls, privacy-minimized public dataset hosting (with identified customer fields removed), and honest disclosure of analytical limits, it provides a dependable foundation for understanding global delivery performance—and a clear roadmap toward timestamped, shipment-level, predictive supply chain analytics in future iterations.

---

*For full mathematical formulas, complete 23-region tables, preprocessing details, validation history, and academic references, see [research_paper.md](research_paper.md).*

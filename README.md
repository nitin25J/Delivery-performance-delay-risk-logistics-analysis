<div align="center">

# 🚚 Delivery Performance, Delay Risk & Logistics Efficiency Analysis.

### An End-to-End Global Supply Chain Analytics Platform

A reproducible analytics solution for measuring delivery performance,
identifying delay patterns, evaluating shipping-mode efficiency,
and uncovering regional logistics trends.

<br>

<a href="https://delivery-logistics-dashboard.streamlit.app/">
  <img src="https://img.shields.io/badge/🚀_Live_Dashboard-Open_App-FF4B4B?style=for-the-badge" alt="Live Dashboard">
</a>

<a href="https://huggingface.co/datasets/Nitin25j/delivery-performance-logistics-public-data">
  <img src="https://img.shields.io/badge/🤗_Dataset-Hugging_Face-yellow?style=for-the-badge" alt="Dataset">
</a>

<a href="backend/reports/phase8/ieee_manuscript/research_paper_ieee.pdf">
  <img src="https://img.shields.io/badge/📄_Research_Paper-IEEE_Style-blue?style=for-the-badge" alt="Research Paper">
</a>

<br><br>

<img src="https://img.shields.io/badge/Python-3.14-blue?logo=python" alt="Python">
<img src="https://img.shields.io/badge/Streamlit-Dashboard-red?logo=streamlit" alt="Streamlit">
<img src="https://img.shields.io/badge/Pandas-Analytics-150458?logo=pandas" alt="Pandas">
<img src="https://img.shields.io/badge/Plotly-Visualization-3F4F75?logo=plotly" alt="Plotly">
<img src="https://img.shields.io/badge/Tests-78_Passing-brightgreen" alt="Tests">

<br>

**180,519 Records** &nbsp; • &nbsp; **5 KPIs** &nbsp; • &nbsp; **5 Analytical Dashboard Pages**

</div>

---



## 1. Project Overview

### About the Project

The **Delivery Performance, Delay Risk, and Logistics Efficiency Analysis in Global Supply Chain Operations** project is an end-to-end data analytics platform designed to evaluate delivery performance and identify patterns affecting logistics efficiency across global supply chain operations.

The platform transforms raw supply chain records into structured, measurable insights through a reproducible analytical pipeline, a centralized KPI engine, automated validation and an interactive Streamlit dashboard.

The analysis focuses on understanding not only how frequently deliveries are delayed, but also how severely delivery durations exceed scheduled commitments.

### Problem Statement

Global supply chain operations face several challenges when monitoring delivery performance:

- **Delivery Delays:** Difficulty identifying how frequently deliveries exceed their scheduled shipping duration.
- **Delay Severity:** Overall averages can hide the actual magnitude of positive delivery delays.
- **Shipping Mode Efficiency:** Different shipping modes exhibit different delivery patterns and delay burdens.
- **Regional Performance:** Regional variations can be overlooked when analysis relies only on global averages.
- **Order Lifecycle Issues:** Including cancelled, pending or fraud-flagged records in delivery KPIs can produce misleading results.
- **Data Quality:** Encoding inconsistencies, missing values and incorrectly structured address fields can affect analytical reliability.
- **Reporting Limitations:** Static reports provide limited opportunities for interactive filtering and performance comparison.

### Project Objectives

The project was developed with the following objectives:

1. Build a reproducible data ingestion and cleaning pipeline while preserving the original raw dataset.
2. Perform exploratory data analysis to understand delivery-duration distributions and operational patterns.
3. Develop a centralized analytical engine implementing five documented Key Performance Indicators (KPIs).
4. Establish explicit cohort definitions to distinguish completed, non-cancelled and cancelled records.
5. Compare delivery outcomes across shipping modes, geographical regions, markets and customer segments.
6. Develop an interactive dashboard with shared filters and Light/Dark theme support.
7. Implement automated testing and validation for analytical correctness, data quality and dashboard behaviour.
8. Publish a minimized public dataset and document the dataset's provenance and licensing.
9. Prepare a research manuscript documenting the methodology, findings, analytical limitations and project architecture.

### Core Capabilities

| Capability | Description |
|---|---|
| Data Engineering | Encoding-aware ingestion, deterministic cleaning and validation |
| Exploratory Data Analysis | Distribution analysis and cross-dimensional comparisons |
| KPI Analytics | Five documented delivery and logistics performance indicators |
| Cohort Analysis | Explicit separation of eligible, non-cancelled and cancelled records |
| Shipping Analysis | Comparative analysis of four shipping modes |
| Regional Analysis | Delivery-delay comparisons across 23 geographical regions |
| Interactive Visualization | Streamlit dashboard with Plotly charts and shared filters |
| Quality Assurance | Automated pytest and Streamlit AppTest validation |
| Public Data Governance | Minimized dataset with identified customer fields removed |
| Research Documentation | Technical report, executive summary and IEEE-style working paper |

### Project Context and Dataset Provenance

This project was developed in the **Unified Mentor – APL Logistics (KWE Group) internship context**.

The dataset used for the analysis is a verified derivative of the publicly available **DataCo SMART SUPPLY CHAIN FOR BIG DATA ANALYSIS** research dataset.

- Original source: [Mendeley Data – DataCo SMART SUPPLY CHAIN FOR BIG DATA ANALYSIS](https://data.mendeley.com/datasets/8gx2fvg2k6/5)
- Version: 5
- DOI: `10.17632/8gx2fvg2k6.5`
- License: [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/)

**Important:** The dataset is not verified APL Logistics operational data. Its local filename reflects the internship project packaging; its verified provenance is the public DataCo research dataset. The public derivative includes documented column omissions and data transformations.




## 2. Dataset Summary

The project uses a verified derivative of the public DataCo supply chain research dataset. The same 180,519 records are retained throughout the processing pipeline.

### Dataset Statistics

| Dataset Stage | Records | Columns | Encoding |
|---|---:|---:|---|
| Official DataCo V5 | 180,519 | 53 | cp1252 |
| Local Raw Dataset | 180,519 | 40 | cp1252 |
| Cleaned Dataset | 180,519 | 45 | UTF-8 |
| Public Minimized Dataset | 180,519 | 10 | UTF-8 |

### Data Processing Flow

```mermaid
flowchart TD
    A["Official DataCo V5<br/>180,519 Records · 53 Columns"]
    B["Local Raw Dataset<br/>180,519 Records · 40 Columns"]
    C["Data Ingestion<br/>Encoding fallback · Schema checks"]
    D["Data Cleaning<br/>Missing-value repair · Normalization"]
    E["Cleaned Dataset<br/>180,519 Records · 45 Columns"]
    F["Data Minimization<br/>Remove unnecessary identifying fields"]
    G["Public Dataset<br/>180,519 Records · 10 Columns"]
    H["Hugging Face Hub<br/>Public dataset hosting"]

    A -. "Verified provenance" .-> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H

    style A fill:#253B5B,color:#FFFFFF,stroke:#5484C8
    style B fill:#253B5B,color:#FFFFFF,stroke:#5484C8
    style C fill:#174B65,color:#FFFFFF,stroke:#48A6C8
    style D fill:#174B65,color:#FFFFFF,stroke:#48A6C8
    style E fill:#244B70,color:#FFFFFF,stroke:#5484C8
    style F fill:#594525,color:#FFFFFF,stroke:#D3A64B
    style G fill:#28543F,color:#FFFFFF,stroke:#61A982
    style H fill:#28543F,color:#FFFFFF,stroke:#61A982
```

### Data Quality and Transformation

- **Encoding:** Raw data was successfully loaded using `cp1252` and the cleaned output was saved as UTF-8.
- **Missing Values:** 11 missing cells in the raw dataset were addressed through documented remediation; the cleaned dataset contains zero missing cells.
- **Duplicates:** No exact duplicate rows were identified.
- **Data Preservation:** All 180,519 records were retained; the original raw dataset was not modified.
- **Column Minimization:** The public dataset retains only 10 operational columns needed for the analytical dashboard.
- **Privacy:** Identified customer fields, unnecessary identifiers and unverified coordinates were excluded from the public dataset.

### Public Dataset

The minimized dataset is available through Hugging Face:

[View Public Logistics Dataset](https://huggingface.co/datasets/Nitin25j/delivery-performance-logistics-public-data)

The public derivative is distributed under **CC BY 4.0**, with source attribution and documented modifications.

**Note:** The analytical unit of observation is a data record, not a verified unique physical shipment.



## 3. System Architecture

The application follows a modular architecture that separates data processing, analytical computation, dashboard presentation, testing and public data hosting.

### Architecture Flow

```mermaid
flowchart TD
    A["DATA SOURCES<br/>Raw CSV · Cleaned CSV<br/>Public Minimized CSV"]

    B["INGESTION & CLEANING<br/>Pandas Data Loader<br/>Encoding Fallback · Validation<br/>Data Quality Checks"]

    C["ANALYTICS ENGINE<br/>Exploratory Data Analysis<br/>Cohort Reconciliation<br/>Five KPI Calculations"]

    D["PRESENTATION LAYER<br/>Streamlit Dashboard<br/>Executive Landing Page<br/>Five Analytical Pages"]

    E["QUALITY & VALIDATION<br/>78 Automated Tests<br/>pytest · Streamlit AppTest<br/>Regression Checks"]

    F["DATA GOVERNANCE<br/>10-Column Public Dataset<br/>Identified Customer Fields Removed<br/>CC BY 4.0 Attribution"]

    G["DEPLOYMENT & HOSTING<br/>GitHub · Hugging Face Hub<br/>Streamlit Community Cloud"]

    A --> B --> C --> D

    E -. "Validates" .-> B
    E -. "Validates" .-> C
    E -. "Validates" .-> D

    F -. "Governs public data" .-> A
    G -. "Hosts application and data" .-> D
    G -. "Hosts public dataset" .-> F

    style A fill:#253B5B,color:#FFFFFF,stroke:#5484C8
    style B fill:#174B65,color:#FFFFFF,stroke:#48A6C8
    style C fill:#46366B,color:#FFFFFF,stroke:#987BD3
    style D fill:#654522,color:#FFFFFF,stroke:#D3A64B
    style E fill:#28543F,color:#FFFFFF,stroke:#61A982
    style F fill:#28543F,color:#FFFFFF,stroke:#61A982
    style G fill:#35465E,color:#FFFFFF,stroke:#829AB8
```

### Architecture Components

| Layer | Main Responsibilities |
|---|---|
| Data Sources | Raw, cleaned and public minimized datasets |
| Ingestion & Cleaning | Encoding fallback, preprocessing and validation |
| Analytics Engine | EDA, cohort definitions and centralized KPI calculations |
| Presentation | Streamlit dashboard, filters, charts and themes |
| Quality & Validation | Automated analytics and dashboard regression tests |
| Data Governance | Public data minimization and source attribution |
| Deployment | GitHub source control, Hugging Face dataset hosting and Streamlit Cloud |

### Application Design

- **Backend:** Centralized analytics modules maintain reusable KPI calculations and data-processing logic.
- **Frontend:** Streamlit presents interactive charts, KPI cards, filters and analytical pages.
- **Data Loading:** The application supports local-first loading with a public dataset URL fallback.
- **Testing:** Automated tests validate data cleaning, KPI results, dashboard behaviour and theme functionality.
- **Deployment:** The dashboard runs on Streamlit Community Cloud, while the minimized public dataset is hosted on Hugging Face Hub.


## 4. Key Performance Indicators

The analytics engine implements five record-level KPIs using the **primary eligible cohort of 59,491 completed, non-cancelled records**.

### KPI Results

| KPI | Performance Indicator | Result |
|---|---|---:|
| KPI-1 | On-Time Delivery Rate (Early + Exact) | **42.5140%** |
| KPI-2 | Average Positive Delivery Delay | **1.5969 days** |
| KPI-3 | Late Delivery Risk Ratio | **57.4860%** |
| KPI-4 | Shipping Mode Efficiency Index | **51.3213 – 88.1163** |
| KPI-5 | Regional Delay Index | **94.3260 – 106.1378** |

### KPI Definitions and Findings

**1. On-Time Delivery Rate**

Measures the percentage of eligible records delivered early or exactly within the scheduled shipping duration.

- Result: 42.5140%
- Early deliveries: 23.7616%
- Exact on-time deliveries: 18.7524%
- Delayed records: 57.4860%

**2. Average Positive Delivery Delay**

Measures the average number of days late, considering only records whose actual shipping duration exceeds the scheduled duration.

- Result: 1.5969 days
- Median delay: 1 day
- Maximum delay: 4 days

**3. Late Delivery Risk Ratio**

Measures the proportion of records carrying the source-provided `Late_delivery_risk` flag.

- Result: 57.4860%
- Disagreements with duration-based delay classification in non-cancelled records: 0.

This is a source-supplied deterministic indicator, not an independent machine-learning prediction.

**4. Shipping Mode Efficiency Index**

A project-defined comparative index measuring normalized positive-delay burden across shipping modes.

- Highest: Same Day — 88.1163
- Lowest: Second Class — 51.3213
- First Class recorded a 100.00% delayed rate, with delays bounded at one day.

**5. Regional Delay Index**

A project-defined index comparing each region's delayed-record rate against the overall primary-cohort delay rate. A value of 100 represents the cohort average.

- Highest: South of USA — 106.1378
- Lowest: West Africa — 94.3260

**Interpretation:** Shipping modes exhibit the largest observed performance differences, while regional, market and customer-segment results remain comparatively close.

> **Methodological note:** KPI-4 and KPI-5 are project-defined descriptive indices, not externally standardized industry benchmarks. All five KPIs are record-level indicators, and the observed comparisons do not establish causality.



## 5. Interactive Dashboard

The project includes an interactive **Streamlit dashboard** with an executive landing page and five analytical pages. It provides centralized KPI monitoring, visual comparisons and interactive filtering.

**Live Dashboard:** [Open Logistics Analytics Dashboard](https://delivery-logistics-dashboard.streamlit.app/)

### Dashboard Pages

| Page | Key Features |
|---|---|
| Executive Landing Page | Project overview, headline KPI cards, cohort methodology and navigation |
| Delivery Overview | Delivery outcomes, actual vs. scheduled duration and cohort reconciliation |
| Delay Risk Analysis | Source risk-flag analysis, delay classification and cancellation patterns |
| Shipping Mode Comparison | Shipping-mode delay rates, efficiency indices and positive-delay burden |
| Regional Analysis | Regional delay rates, Regional Delay Index and low-volume warnings |
| Customer Segment Analysis | Segment-wise delivery outcomes, delay rates and cancellation comparisons |

### Interactive Features

- **Shared Filters:** Market, Order Region, Shipping Mode and Customer Segment.
- **Dynamic KPIs:** Metrics and benchmarks recalculate based on selected filters.
- **Interactive Charts:** Plotly visualizations for exploring delivery patterns and comparisons.
- **Theme Switching:** Light Mode and Dark Mode.
- **Data Governance:** Dashboard outputs and exports are restricted to aggregate, non-identifying metrics.
- **Empty-State Handling:** Graceful responses when selected filters return no eligible records.

### Dashboard Access

The application is deployed through **Streamlit Community Cloud** and uses the public minimized logistics dataset hosted on Hugging Face Hub, with support for local-first data loading.

[Access the Live Application](https://delivery-logistics-dashboard.streamlit.app/)


## 6. Technology Stack & Tools

The project uses a Python-based analytics stack for data processing, KPI computation, visualization, testing and deployment.

### Technology Architecture

```mermaid
flowchart TD
    A["Python"] --> B["Data Processing"]
    B --> B1["Pandas"]
    B --> B2["NumPy"]

    B --> C["Exploratory Data Analysis"]
    C --> C1["Matplotlib"]
    C --> C2["Seaborn"]

    C --> D["KPI & Analytics Engine"]
    D --> E["Interactive Dashboard"]
    E --> E1["Streamlit"]
    E --> E2["Plotly"]

    E --> F["Testing & Validation"]
    F --> F1["pytest"]
    F --> F2["Streamlit AppTest"]

    F --> G["Deployment & Hosting"]
    G --> G1["GitHub"]
    G --> G2["Hugging Face Hub"]
    G --> G3["Streamlit Community Cloud"]

    classDef core fill:#17365D,stroke:#4A90C2,color:#FFFFFF
    classDef tools fill:#E8F1FA,stroke:#4A90C2,color:#17365D
    classDef deploy fill:#DDF3E4,stroke:#39875A,color:#174A2B

    class A,D,E core
    class B,B1,B2,C,C1,C2,E1,E2,F,F1,F2 tools
    class G,G1,G2,G3 deploy
```

### Tools & Their Roles

| Category | Technologies |
|---|---|
| Language | Python |
| Data Processing | Pandas, NumPy |
| Data Visualization | Matplotlib, Seaborn, Plotly |
| Dashboard | Streamlit |
| Testing | pytest, Streamlit AppTest |
| Version Control | Git, GitHub |
| Dataset Hosting | Hugging Face Hub |
| Deployment | Streamlit Community Cloud |

---



## 7. Project Directory Structure

```text
Delivery-performance-delay-risk-logistics-analysis/
│
├── backend/
│   ├── src/
│   │   ├── data_loader.py
│   │   ├── data_cleaning.py
│   │   ├── utils.py
│   │   └── eda.py
│   │
│   ├── tests/
│   │
│   └── reports/
│       └── phase8/
│           ├── research_paper.md
│           ├── executive_summary.md
│           └── ieee_manuscript/
│               └── research_paper_ieee.pdf
│
├── dataset/
│   └── Dataset-related assets
│
├── frontend/
│   └── Dashboard interface
│
├── .gitignore
├── pytest.ini
├── requirements.txt
└── README.md
```

### Directory Overview

| Directory / File | Purpose |
|---|---|
| `backend/src/` | Data ingestion, cleaning and exploratory analysis |
| `backend/tests/` | Automated analytics and application tests |
| `backend/reports/` | Research documentation and project reports |
| `dataset/` | Dataset-related assets |
| `frontend/` | Dashboard interface components |
| `pytest.ini` | Pytest configuration |
| `requirements.txt` | Python dependencies |
| `.gitignore` | Excludes files from version control |



## 9. Testing & Validation

The project uses automated tests to validate data processing, analytics calculations, dashboard behavior and data-quality rules.

### Testing Workflow

```mermaid
flowchart TD
    A["Project Code"] --> B["pytest Test Suite"]
    B --> C["Data Loader Tests"]
    B --> D["Data Cleaning Tests"]
    B --> E["EDA & Analytics Tests"]
    B --> F["Dashboard & Theme Tests"]
    B --> G["Validation Regression Tests"]

    C --> H["Test Results"]
    D --> H
    E --> H
    F --> H
    G --> H

    H --> I["78 Passed · 0 Failed"]

    classDef process fill:#17365D,stroke:#4A90C2,color:#FFFFFF
    classDef result fill:#28543F,stroke:#61A982,color:#FFFFFF

    class A,B,C,D,E,F,G,H process
    class I result
```

### Test Suite Summary

| Test Area | Tests |
|---|---:|
| Analytics | 11 |
| Dashboard | 8 |
| Data Cleaning | 10 |
| Data Loader | 6 |
| Exploratory Data Analysis | 19 |
| Public Dataset Loader | 6 |
| Theme Manager | 13 |
| Validation Regression | 5 |
| **Total** | **78** |

### Run Tests Locally

From the repository root:

```bash
python -m pytest backend/tests -v
```

### Recorded Validation Result

| Metric | Result |
|---|---:|
| Tests Passed | 78 |
| Tests Failed | 0 |
| Test Framework | pytest |
| Dashboard Testing | Streamlit AppTest |

The results above represent the recorded project validation run; rerun the test suite after making code changes to verify the current state.



## 10. Key Findings & Business Insights

The analysis identifies differences in delivery outcomes across shipping modes, regions and customer segments.

### Key Analytical Findings

```mermaid
flowchart TD
    A["Logistics Performance Analysis"] --> B["Delivery Outcomes"]
    A --> C["Shipping Mode"]
    A --> D["Regional Performance"]
    A --> E["Data Quality"]

    B --> B1["42.51% On-Time"]
    B --> B2["57.49% Delayed"]

    C --> C1["Same Day: SMEI 88.12"]
    C --> C2["Second Class: SMEI 51.32"]

    D --> D1["South of USA: RDI 106.14"]
    D --> D2["West Africa: RDI 94.33"]

    E --> E1["180,519 Records"]
    E --> E2["Zero Exact Duplicates"]

    classDef main fill:#17365D,stroke:#4A90C2,color:#FFFFFF
    classDef finding fill:#E8F1FA,stroke:#4A90C2,color:#17365D

    class A main
    class B,C,D,E,B1,B2,C1,C2,D1,D2,E1,E2 finding
```

### Findings at a Glance

| Area | Finding | Interpretation |
|---|---|---|
| Delivery Performance | 42.51% on-time delivery | Less than half of eligible deliveries were on time |
| Delivery Delays | Average positive delay of 1.60 days | Delayed deliveries exceeded scheduled duration by approximately 1.6 days on average |
| Shipping Modes | SMEI ranged from 51.32 to 88.12 | Observed efficiency varied across shipping modes |
| First Class | 100% delayed, with a one-day overrun | The observed records show a consistent one-day delay |
| Regional Performance | RDI ranged from 94.33 to 106.14 | Regional delay performance differed from the overall cohort benchmark |
| Data Quality | Zero exact duplicate rows | No exact duplicate records were detected |

### Business Implications

- **Delivery Monitoring:** Track delayed deliveries and positive delay duration to identify service-performance gaps.
- **Shipping Strategy:** Compare shipping modes using delay rates and efficiency measures before making operational decisions.
- **Regional Monitoring:** Investigate regions with higher-than-benchmark delay indices.
- **Performance Reporting:** Use consistent cohorts and KPI definitions to support meaningful comparisons.

> **Interpretation Note:** These are observational findings from the available dataset. They identify patterns and differences, not proven causes of delivery delays.



## 11. Methodology, Limitations & Analytical Scope

### Analysis Methodology

The analysis follows a structured workflow from raw data ingestion to KPI interpretation.

```mermaid
flowchart TD
    A["Source Dataset<br/>180,519 Records"] --> B["Data Ingestion & Validation"]
    B --> C["Data Cleaning<br/>Encoding, Missing Values & Normalization"]
    C --> D["Cleaned Dataset<br/>180,519 Records"]
    D --> E["Cancellation & Completeness Checks"]

    E --> F["Non-Canceled Reference Cohort<br/>172,765 Records"]
    E --> G["Canceled Records<br/>7,754 Records"]

    F --> H["Primary Eligible Cohort<br/>59,491 Complete Records"]
    H --> I["EDA & KPI Computation"]
    I --> J["Dashboard & Business Insights"]

    classDef source fill:#17365D,stroke:#4A90C2,color:#FFFFFF
    classDef process fill:#E8F1FA,stroke:#4A90C2,color:#17365D
    classDef output fill:#28543F,stroke:#61A982,color:#FFFFFF

    class A,D,F,G,H source
    class B,C,E,I process
    class J output
```

### Cohort Definition

| Cohort | Records | Purpose |
|---|---:|---|
| Full Dataset | 180,519 | Overall dataset reference |
| Non-Canceled Reference Cohort | 172,765 | Supporting analysis of non-canceled records |
| Canceled Records | 7,754 | Cancellation-related analysis |
| Primary Eligible Cohort | 59,491 | Main delivery KPI calculations |

The primary eligible cohort consists of complete, non-canceled records and represents approximately **32.96%** of the full dataset.

### Analytical Approach

- **Data Preparation:** Encoding fallback, missing-value handling, whitespace normalization and data validation.
- **Exploratory Analysis:** Examine delivery outcomes, delay duration, shipping modes, regions and customer segments.
- **KPI Computation:** Calculate five defined performance indicators using documented cohort rules.
- **Comparative Analysis:** Compare observed delivery patterns across operational dimensions.
- **Visualization:** Present findings through interactive dashboard pages and supporting charts.

### Limitations & Scope

| Limitation | Analytical Implication |
|---|---|
| Dataset Provenance | The dataset is derived from the public DataCo SMART SUPPLY CHAIN dataset, not verified APL Logistics operational data. |
| Record-Level Data | Each observation represents a record; a unique shipment-level identifier was not verified. |
| Predictive Modeling | The late-delivery risk ratio uses a source-provided deterministic flag. It is not an ML prediction model. |
| Custom Indices | SMEI and RDI are project-defined analytical measures, not standardized industry benchmarks. |
| Causal Inference | Observed associations and differences do not establish causal relationships. |
| Data Availability | Analysis is limited to the fields and records available in the source dataset. |

### Important Interpretation Notes

- The main delivery KPIs use the **59,491-record primary eligible cohort**, unless otherwise stated.
- The late-delivery risk flag is a deterministic source field and was checked against duration-based delay classification for non-canceled records.
- SMEI and RDI are intended for comparative analysis within this project.
- Results should not be interpreted as verified operational performance measurements for APL Logistics.



## 12. Research Paper & Documentation

The project includes research documentation covering the problem context, dataset, methodology, KPI definitions, analytical findings and limitations.

### Research Documentation

| Document | Description |
|---|---|
| [Executive Summary](backend/reports/phase8/executive_summary.md) | Concise overview of the project, methodology and key findings |
| [Research Paper](backend/reports/phase8/research_paper.md) | Detailed explanation of the analysis and results |
| [IEEE-Style Manuscript (PDF)](backend/reports/phase8/ieee_manuscript/research_paper_ieee.pdf) | Final formatted research manuscript |

### Documentation Workflow

```mermaid
flowchart TD
    A["Project Implementation"] --> B["Research & Analysis"]
    B --> C["Executive Summary"]
    B --> D["Detailed Research Paper"]
    D --> E["IEEE-Style PDF Manuscript"]

    classDef source fill:#17365D,stroke:#4A90C2,color:#FFFFFF
    classDef output fill:#28543F,stroke:#61A982,color:#FFFFFF

    class A,B source
    class C,D,E output
```

### Research Note

The IEEE-style document is a project research working paper. It has not been represented as formally peer-reviewed or published in an academic journal or conference.


## 13. Future Enhancements

The platform can be extended with additional analytical capabilities and operational intelligence.

### Enhancement Roadmap

```mermaid id="m2q8vp"
flowchart TD
    A["Current Analytics Platform"] --> B["Predictive Analytics"]
    A --> C["Advanced Monitoring"]
    A --> D["Expanded Data Integration"]
    A --> E["Decision Support"]

    B --> B1["ML-Based Delay Prediction"]
    B --> B2["Model Explainability"]

    C --> C1["Performance Trend Monitoring"]
    C --> C2["Automated Reports & Alerts"]

    D --> D1["Shipment-Level Identifiers"]
    D --> D2["Additional Logistics Data Sources"]

    E --> E1["Delay Risk Recommendations"]
    E --> E2["Scenario-Based Analysis"]

    classDef current fill:#17365D,stroke:#4A90C2,color:#FFFFFF
    classDef future fill:#E8F1FA,stroke:#4A90C2,color:#17365D

    class A current
    class B,C,D,E,B1,B2,C1,C2,D1,D2,E1,E2 future
```

### Potential Improvements

| Area | Proposed Enhancement |
|---|---|
| Predictive Analytics | Develop and evaluate ML models for delivery-delay prediction using suitable labeled data |
| Explainable AI | Identify influential features behind model predictions |
| Monitoring | Add historical performance trends and automated reporting |
| Data Integration | Integrate verified shipment-level operational data where available |
| Decision Support | Develop recommendations and scenario analysis for logistics planning |
| Scalability | Improve data processing and dashboard performance for larger datasets |

> **Note:** Predictive modeling and operational recommendations would require appropriate data, validation and evaluation before being used for real-world decisions.


## 14. Dataset Attribution, License & Project Links

### Dataset Attribution

This project uses a modified derivative of the publicly available **DataCo SMART SUPPLY CHAIN FOR BIG DATA ANALYSIS** dataset.

**Original Dataset:** Fabian Constante, Fernando Silva and António Pereira, *DataCo SMART SUPPLY CHAIN FOR BIG DATA ANALYSIS*, Mendeley Data, Version 5.

- [Original Dataset — Mendeley Data](https://doi.org/10.17632/8gx2fvg2k6.5)
- **License:** [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/)

The public derivative used in this project was modified through data minimization and removal of direct identifying fields. The original dataset is not verified APL Logistics operational data.

### Project Links

| Resource | Link |
|---|---|
| GitHub Repository | [View Source Code](https://github.com/nitin25J/Delivery-performance-delay-risk-logistics-analysis) |
| Live Dashboard | [Open Streamlit Dashboard](https://delivery-logistics-dashboard.streamlit.app/) |
| Public Dataset | [Hugging Face Dataset](https://huggingface.co/datasets/Nitin25j/delivery-performance-logistics-public-data) |
| Research Paper | [IEEE-Style PDF](backend/reports/phase8/ieee_manuscript/research_paper_ieee.pdf) |

---

<div align="center">

### Delivery Performance, Delay Risk & Logistics Efficiency Analysis

**Turning logistics data into measurable operational insights.**

[GitHub](https://github.com/nitin25J/Delivery-performance-delay-risk-logistics-analysis) · [Live Dashboard](https://delivery-logistics-dashboard.streamlit.app/) · [Dataset](https://huggingface.co/datasets/Nitin25j/delivery-performance-logistics-public-data)

</div>


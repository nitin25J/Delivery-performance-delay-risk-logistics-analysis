# Delivery Performance, Delay Risk, and Logistics Efficiency Analysis in Global Supply Chain Operations

**Developer:** Nitin  
**Repository:** https://github.com/nitin25J/Delivery-performance-delay-risk-logistics-analysis  
**Status:** Phase 1 & Phase 2 Completed | Phase 3 (EDA) Upcoming

## Project Objectives

This project provides a modular, reproducible Python and Streamlit foundation to analyze global supply chain delivery performance, delay risk, and logistics efficiency using the `APL_Logistics.csv` dataset.

Core objectives across project phases:

- Establish a clean, maintainable three-folder architecture (`frontend/`, `backend/`, `dataset/`).
- Profile, validate, and clean raw supply chain records without deleting legitimate orders, overwriting conflicting source flags, or inventing missing values.
- Support upcoming exploratory data analysis, delay-risk investigation, shipping-mode comparisons, regional performance analysis, and customer-segment views.

## Technology Stack

- **Language:** Python 3.10+
- **Frontend / Web App:** Streamlit
- **Data Processing:** Pandas, NumPy
- **Visualization:** Plotly, Matplotlib, Seaborn
- **Spreadsheet Support:** OpenPyXL
- **Testing:** pytest

## Project Architecture

```text
Delivery-performance-delay-risk-logistics-analysis/
│
├── frontend/
│   ├── app.py                              # Streamlit entry point
│   ├── pages/
│   │   ├── 1_Delivery_Overview.py          # Placeholder page (planned)
│   │   ├── 2_Delay_Risk_Analysis.py        # Placeholder page (planned)
│   │   ├── 3_Shipping_Mode_Comparison.py   # Placeholder page (planned)
│   │   ├── 4_Regional_Analysis.py          # Placeholder page (planned)
│   │   └── 5_Customer_Segment_Analysis.py  # Placeholder page (planned)
│   └── assets/                             # Static assets
│
├── backend/
│   ├── __init__.py                         # Backend package initializer
│   ├── src/
│   │   ├── __init__.py                     # Source package initializer
│   │   ├── data_loader.py                  # Encoding-aware loader & safe CSV writer
│   │   ├── data_cleaning.py                # Phase 2 profiling, validation & cleaning pipeline
│   │   ├── analytics.py                    # Placeholder for upcoming analytics module
│   │   └── utils.py                        # Path, whitespace, and ZIP formatting utilities
│   ├── tests/
│   │   ├── __init__.py                     # Test package initializer
│   │   ├── test_data_loader.py             # Data loader unit tests
│   │   └── test_data_cleaning.py           # Phase 2 cleaning pipeline unit tests
│   └── reports/
│       └── phase2/
│           ├── data_quality_report.csv     # Aggregate data quality summary (no PII)
│           └── data_profile.txt            # Aggregate dataset profile report (no PII)
│
├── dataset/
│   ├── README.md                           # Local dataset placement & privacy notes
│   ├── raw/
│   │   └── .gitkeep                        # Place APL_Logistics.csv here locally
│   └── processed/
│       └── .gitkeep                        # Cleaned CSV is generated here locally
│
├── README.md                               # Project documentation
├── requirements.txt                        # Python dependencies
├── pytest.ini                              # pytest configuration
└── .gitignore                              # Excludes datasets, secrets, caches, venvs
```

## Local Dataset Setup

Actual dataset files are excluded from GitHub to protect customer-level data and keep the repository lightweight. See [dataset/README.md](dataset/README.md) for details.

1. Place the original raw CSV locally at:

```text
dataset/raw/APL_Logistics.csv
```

2. Generate the cleaned dataset locally at `dataset/processed/cleaned_logistics.csv`:

```bash
python -m backend.src.data_cleaning
```

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/nitin25J/Delivery-performance-delay-risk-logistics-analysis.git
cd Delivery-performance-delay-risk-logistics-analysis
```

### 2. Create and Activate a Virtual Environment

**Windows (PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

## Running the Project

Run all commands from the project root directory.

### Run the Phase 2 Data Cleaning Pipeline

```bash
python -m backend.src.data_cleaning
```

### Run the Streamlit Application

```bash
streamlit run frontend/app.py
```

The application opens in your default browser (typically at `http://localhost:8501`).

### Run Automated Tests

```bash
python -m pytest backend/tests -v
```

## Project Roadmap

- **Phase 1 — Project Setup and Architecture (Completed):** Modular project setup, dependency configuration, encoding-aware Pandas data loader, and Streamlit multipage application shell.
- **Phase 2 — Data Understanding and Cleaning (Completed):** Dataset profiling, missing-value and shifted-address handling, duplicate checks, validation rules, whitespace normalization, non-destructive delivery validation flags, aggregate quality reports, and unit tests.
- **Phase 3 — Exploratory Data Analysis (Upcoming):** Detailed exploratory analysis of delivery distributions, delay risk, shipping modes, regions, and customer segments.

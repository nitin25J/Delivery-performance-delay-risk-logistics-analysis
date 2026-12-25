# Dataset Directory

This directory holds local logistics dataset files used by the project.

## Required Local Placement

Place the original raw dataset here (unmodified):

```text
dataset/raw/APL_Logistics.csv
```

After running the Phase 2 data cleaning pipeline, the generated cleaned dataset is written here:

```text
dataset/processed/cleaned_logistics.csv
```

## Why Dataset Files Are Excluded From GitHub

All actual CSV and Excel dataset files (`*.csv`, `*.xlsx`, `*.xls`) are excluded from version control via the root `.gitignore` for data privacy, repository size hygiene, and to avoid publishing customer-level records (names, addresses, ZIP codes, or order-level exports).

The `.gitkeep` files inside `dataset/raw/` and `dataset/processed/` preserve the folder layout on GitHub while keeping the actual data files local.

## How to Run Locally After Placing the Dataset

1. Place `APL_Logistics.csv` in `dataset/raw/APL_Logistics.csv`.
2. From the project root, run the Phase 2 cleaning pipeline to generate `dataset/processed/cleaned_logistics.csv` and refresh the aggregate reports in `backend/reports/phase2/`:

```bash
python -m backend.src.data_cleaning
```

3. Run the automated test suite:

```bash
python -m pytest backend/tests -v
```

4. Launch the Streamlit application:

```bash
streamlit run frontend/app.py
```

## Notes

- Never edit or overwrite `dataset/raw/APL_Logistics.csv`.
- When loading `dataset/processed/cleaned_logistics.csv` in Pandas, read `Customer Zipcode` as a string (`dtype={"Customer Zipcode": str}`) to preserve leading zeros.

# Phase 7 — Step 3: Public Dataset Publication & Cloud Loading Setup

- **Project:** Delivery Performance, Delay Risk, and Logistics Efficiency Analysis in Global Supply Chain Operations
- **Developer:** Nitin
- **GitHub Repository:** https://github.com/nitin25J/Delivery-performance-delay-risk-logistics-analysis
- **Baseline Commit:** `9535af6c63a0d5b12989d1ae54f511a489a28507` (`main`)
- **Status:** **PUBLISHED & ANONYMOUSLY VERIFIED** *(ready for Streamlit Community Cloud deployment review)*

---

## 1. Public Hugging Face Dataset Hosting

- **Account Username:** `Nitin25j`
- **Repository ID:** `Nitin25j/delivery-performance-logistics-public-data`
- **Repository Type:** `dataset`
- **Visibility:** **Public** (`private: False`)
- **Repository URL:** https://huggingface.co/datasets/Nitin25j/delivery-performance-logistics-public-data
- **Direct CSV Download URL (unauthenticated):**
  https://huggingface.co/datasets/Nitin25j/delivery-performance-logistics-public-data/resolve/main/cleaned_logistics_public.csv
- **Uploaded Files:** `README.md` (CC BY 4.0 dataset card), `cleaned_logistics_public.csv` (`15.15 MB`) *(plus Hugging Face auto-generated `.gitattributes`)*.

No raw CSV, full 45-column cleaned CSV, customer identifiers, environment files, or credentials were uploaded.

---

## 2. Architecture

1. **GitHub:** Stores project source code, tests, and aggregate non-PII reports only (datasets remain gitignored).
2. **Hugging Face Hub (Public Dataset Repo):** Hosts the sanitized 10-column CSV (`cleaned_logistics_public.csv`) with zero authentication required for downloads.
3. **Streamlit Community Cloud:** Hosts the five-page dashboard (`frontend/app.py`) with **no dataset credentials or tokens** in Streamlit Secrets.

---

## 3. Original & Public Dataset Paths

- **Original Raw Dataset (untouched, local only, gitignored):** `dataset/raw/APL_Logistics.csv`
  SHA-256: `F0EB8308BBF8B80DF166CC3828B1EFB12956AC08BE0E99F71C8DDF811664F685`
- **Original Cleaned Dataset (untouched, local only, gitignored):** `dataset/processed/cleaned_logistics.csv`
  SHA-256: `31C6BA2D2CC7D12F8C071B96D9C0771470AE63CDBFBDAA8E1C8ABD06D623FC59`
- **Sanitized Public Copy (local only, gitignored via `*.csv`):** `dataset/public/cleaned_logistics_public.csv`
  SHA-256: `DF9A69948ADD6F95E92DB55ED85D64ACD829DFF9261F5FDCD5ADD63919E225E5`
- **Local Schema Manifest:** `dataset/public/schema_manifest.json`

---

## 4. Attribution, Provenance & License

Verified cryptographically in [backend/reports/phase7/provenance_verification.md](provenance_verification.md) (`0 / 180,519` differing 40-column row hashes against official Mendeley Data V5 `DataCoSupplyChainDataset.csv`, SHA-256 `fa6d022ed437155e1a2f0378710602848703c8a7f203f7ff5d77805bf8480aa6`):

- **Original Dataset Title:** *DataCo SMART SUPPLY CHAIN FOR BIG DATA ANALYSIS*
- **Original Authors:** Fabian Constante, Fernando Silva, and António Pereira (Instituto Politécnico de Leiria, 2019)
- **Official Source:** https://data.mendeley.com/datasets/8gx2fvg2k6/5
- **DOI:** `10.17632/8gx2fvg2k6.5`
- **License:** **CC BY 4.0** — https://creativecommons.org/licenses/by/4.0/
- **Required Citation:** Constante, Fabian; Silva, Fernando; Pereira, António (2019), “DataCo SMART SUPPLY CHAIN FOR BIG DATA ANALYSIS”, Mendeley Data, V5, doi: 10.17632/8gx2fvg2k6.5.
- **Modifications Documented on HF Dataset Card:** 43 of 53 official columns omitted (including all direct customer-identifying fields, emails, passwords, streets, ZIP codes, IDs, coordinates, and dates), whitespace normalization, `cp1252` → `UTF-8` conversion, and inherited `Customer Id` row order. Does not claim data was collected by APL Logistics or endorsed by the original authors.

---

## 5. Anonymous Public Access Verification

Executed via Python stdlib `urllib.request` with **no** Authorization header, **no** cookies, and **no** Hugging Face token:

| Check | Expected | Actual | Status |
| --- | --- | --- | --- |
| HTTP Status | `200` | `200` *(redirected to `us.aws.cdn.hf.co`)* | PASS |
| Content-Type | CSV UTF-8 | `text/csv; charset=utf-8` | PASS |
| Downloaded File Size | `15,882,806` bytes | `15,882,806` bytes | PASS |
| Download Time | *(measured)* | `17.634s` | INFO |
| Downloaded SHA-256 | `DF9A6994...E225E5` | `DF9A69948ADD6F95E92DB55ED85D64ACD829DFF9261F5FDCD5ADD63919E225E5` | PASS |
| Parsed Shape | `(180519, 10)` | `(180519, 10)` | PASS |
| Exact Column Match | `10 / 10` | `True` | PASS |
| Missing Cells | `0` | `0` | PASS |

---

## 6. Streamlit Loader Configuration

Updated `backend/src/data_loader.py`:

- `DEFAULT_PUBLIC_DATASET_URL` set to:
  `https://huggingface.co/datasets/Nitin25j/delivery-performance-logistics-public-data/resolve/main/cleaned_logistics_public.csv`
- **Priority 1 (Local Development):** Loads `dataset/processed/cleaned_logistics.csv` first when present (`Customer Zipcode` preserved as `string`).
- **Priority 2 (Cloud Deployment):** Falls back to `PUBLIC_DATASET_URL` environment variable override, else `DEFAULT_PUBLIC_DATASET_URL`.
- **Caching & Safety:** `@st.cache_data(max_entries=1)`, `timeout=30`, schema validation against all 10 required columns, clear contextual errors, zero credentials/secrets, zero synthetic data fallback.
- `huggingface_hub` was installed strictly for publication and was **not** added to `requirements.txt`.

---

## 7. Regression Test & KPI Parity Results

- **Full Pytest Suite (`python -m pytest backend/tests -v`):** **`65 passed in 62.24s`** (0 failed, 0 skipped) — includes `test_public_dataset_loader.py` (6 tests), `test_analytics.py` (11), `test_dashboard.py` (8), `test_data_cleaning.py` (10), `test_data_loader.py` (6), `test_eda.py` (19), and `test_validation_regression.py` (5).
- **Automated Streamlit `AppTest` (all 6 scripts):**
  - `frontend/app.py` — PASS (`exceptions=0 | errors=0 | warnings=0`)
  - `frontend/pages/1_Delivery_Overview.py` — PASS (`exceptions=0 | errors=0 | warnings=0`)
  - `frontend/pages/2_Delay_Risk_Analysis.py` — PASS (`exceptions=0 | errors=0 | warnings=0`)
  - `frontend/pages/3_Shipping_Mode_Comparison.py` — PASS (`exceptions=0 | errors=0 | warnings=0`)
  - `frontend/pages/4_Regional_Analysis.py` — PASS (`exceptions=0 | errors=0 | warnings=0`)
  - `frontend/pages/5_Customer_Segment_Analysis.py` — PASS (`exceptions=0 | errors=0 | warnings=0`)
- **Approved Phase 4 KPI Parity (verified on anonymously downloaded CSV and full pytest regression):**
  - Primary eligible cohort: **`59,491`**
  - On-Time Delivery Rate: **`42.5140%`**
  - Delayed record rate: **`57.4860%`**
  - Average positive delay: **`1.5969` days**
  - Late-delivery risk ratio: **`57.4860%`** (`0` disagreements)
  - Shipping Mode Efficiency Index: **`51.3213–88.1163`**
  - Regional Delay Index: **`94.3260–106.1378`**

---

## 8. Remaining Blockers Before Live Deployment

- Review & commit approved Phase 7 Step 2/Step 3 code & documentation changes to `main` (excluding `dataset/public/`, which holds the gitignored CSV and local `schema_manifest.json`).
- Deploy on Streamlit Community Cloud (`main`, entrypoint `frontend/app.py`, recommended Python `3.12`) — no dataset secrets required.
- Verify all five pages live after deployment.

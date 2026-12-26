# Phase 7 — Step 1: Deployment Readiness Audit

- **Project:** Delivery Performance, Delay Risk, and Logistics Efficiency Analysis in Global Supply Chain Operations
- **Developer:** Nitin
- **GitHub Repository:** https://github.com/nitin25J/Delivery-performance-delay-risk-logistics-analysis
- **Audited Baseline:** Branch `main` | Commit `9535af6c63a0d5b12989d1ae54f511a489a28507` (Phases 1–6 published)
- **Target Platform:** Streamlit Community Cloud
- **Overall Readiness Status:** **NOT READY — BLOCKED BY CLOUD DATASET AVAILABILITY** *(application code, imports, and structure are ready; private cloud data access is awaiting design approval)*

---

## 1. Repository & Entrypoint Verification

| Check | Result |
| --- | --- |
| Current branch | `main` |
| HEAD commit | `9535af6c63a0d5b12989d1ae54f511a489a28507` |
| Working tree | Clean (prior to creating this report) |
| Remote `origin` | `https://github.com/nitin25J/Delivery-performance-delay-risk-logistics-analysis.git` |
| Streamlit entrypoint | `frontend/app.py` |
| Multipage discovery | All `5` pages present inside `frontend/pages/` (`1_Delivery_Overview.py` through `5_Customer_Segment_Analysis.py`) |
| Internal imports from repo root | Verified OK (`backend.src.*` and `frontend.dashboard_utils`); zero circular imports |
| Path portability | All paths resolve via `PROJECT_ROOT` (`Path(__file__).resolve()`) — no hardcoded Windows paths |
| Root config files present | `requirements.txt`, `pytest.ini`, `.gitignore`, `README.md` (`.streamlit/`, `packages.txt`, `runtime.txt` do not exist) |
| Secrets protection | `.streamlit/secrets.toml` is ignored (`.gitignore:23:secrets.*`); `.env` is ignored (`.gitignore:17:.env`) |

---

## 2. Streamlit Community Cloud Compatibility

- **Entrypoint & Working Directory:** Streamlit Community Cloud executes from the repository root and launches `frontend/app.py`. Because `frontend/app.py`, `frontend/dashboard_utils.py`, and all five pages prepend `PROJECT_ROOT` to `sys.path`, package-qualified imports (`from backend.src.analytics import ...`) resolve reliably.
- **Linux System Dependencies (`packages.txt`):** **None required.** All runtime packages ship prebuilt Linux wheels (`streamlit`, `pandas`, `numpy`, `plotly`, `matplotlib`, `seaborn`).
- **Memory & Caching Profile:**
  - `cleaned_logistics.csv` on disk: `65,590,892` bytes (`~62.55 MB`).
  - In-memory Pandas DataFrame (`df.memory_usage(deep=True)`): **`93.12 MB`** (`180,519 × 45`, `utf-8`, `Customer Zipcode: string`).
  - Streamlit Community Cloud documented free-tier limits: `690 MB` minimum to `2.7 GB` burst RAM, `0.078–2` CPU cores, up to `50 GB` storage.
  - **Assessment:** `93.12 MB` fits comfortably inside Streamlit Community Cloud RAM when cached via `@st.cache_data`. For cloud deployment, adding `max_entries=1` (or `ttl`) on the cached loader is recommended to avoid retaining duplicate copies during reloads.
- **Optional Theme Config:** Adding `.streamlit/config.toml` (light base theme + navy primary color) is optional; custom CSS is already injected in `frontend/dashboard_utils.py`.

---

## 3. Python Version Recommendation

- **Local Development Environment (Phase 6):** Windows 11, **Python `3.14.0`**.
- **Streamlit Community Cloud Policy (official docs):** Supports actively maintained Python versions receiving security updates; **defaults to Python `3.12`** (selectable under *Advanced settings* during or after deployment).
- **Recommendation:** Deploy on **Python `3.12`**, the platform default with the broadest wheel compatibility across `streamlit`, `pandas`, `numpy`, `plotly`, `matplotlib`, and `seaborn`. Avoid relying on Python `3.14` in production unless verified on the cloud runner.

---

## 4. Runtime Dependency Audit

Actual top-level imports audited via Python `ast` parsing:

- **`frontend/` imports:** `streamlit`, `pandas`, `numpy`, `plotly` (+ stdlib & internal `backend`/`frontend`).
- **`backend/src/` imports:** `pandas`, `numpy`, `matplotlib`, `seaborn` (+ stdlib & internal `backend`).
  - *Important coupling:* `frontend/dashboard_utils.py` imports `backend.src.analytics`, which imports `backend.src.eda`, which imports `matplotlib` and `seaborn` at module import time. Therefore, `matplotlib` and `seaborn` **are currently required at runtime** on Streamlit Community Cloud unless decoupled later.

| Package in `requirements.txt` | Imported at App Runtime? | Recommendation |
| --- | :---: | --- |
| `streamlit` | Yes | Keep in `requirements.txt` (pin compatible range after cloud verification) |
| `pandas` | Yes | Keep in `requirements.txt` (note: Pandas `3.0.1` used locally; verify `>=2.2,<4` or pin tested version on Python `3.12`) |
| `numpy` | Yes | Keep in `requirements.txt` |
| `plotly` | Yes | Keep in `requirements.txt` |
| `matplotlib` | Yes *(transitive via `eda.py`)* | Keep in `requirements.txt` |
| `seaborn` | Yes *(transitive via `eda.py`)* | Keep in `requirements.txt` |
| `openpyxl` | **No** *(not installed locally)* | Move to optional / dev requirements unless Excel export/import is added |
| `pytest` | **No** *(test-only)* | Move to `requirements-dev.txt` to keep cloud installs lighter |

*Note on pinning:* Current `requirements.txt` lists unpinned package names. Separating runtime (`requirements.txt`) and dev/test (`requirements-dev.txt`) plus constraining major versions reduces the risk of unexpected cloud rebuild breakage (especially around Pandas 2.x vs 3.x string-dtype defaults).

---

## 5. Dataset Availability Blocker — **CRITICAL**

- **GitHub Status (Confirmed):** Neither dataset is committed to GitHub (intentional privacy/size design):
  - `git ls-files dataset/` returns only:
    - `dataset/README.md`
    - `dataset/processed/.gitkeep`
    - `dataset/raw/.gitkeep`
  - Zero `.csv`, `.xlsx`, or `.xls` files are tracked outside `backend/reports/`.
- **Local Status (Confirmed):**
  - `dataset/raw/APL_Logistics.csv` — `62,500,190` bytes (local only)
  - `dataset/processed/cleaned_logistics.csv` — `65,590,892` bytes (local only)
- **Expected Path & Loading Chain:**
  1. `frontend/dashboard_utils.py` → `load_cleaned_data_cached()` (`@st.cache_data`)
  2. `backend/src/analytics.py` → `load_kpi_dataset()`
  3. `backend/src/eda.py` → `load_cleaned_dataset()`
  4. `backend/src/data_loader.py` → `load_data_with_metadata(DEFAULT_PROCESSED_DATA_PATH, dtype={"Customer Zipcode": "string"})`
- **What Happens If Deployed Today:** The app boots cleanly, raises `FileNotFoundError` internally (caught cleanly by `load_and_prepare_page`), and displays `"Cleaned dataset not found at dataset/processed/cleaned_logistics.csv."` with no KPIs or charts. **No cloud data access exists yet.**

---

## 6. Secure Private-Storage Recommendations & Comparison

All options keep datasets out of GitHub, avoid public URLs, preserve local loading first, and keep credentials strictly inside Streamlit Secrets.

| Option | Cost | Security / Privacy | Implementation Complexity | Extra Dependency | Trade-offs |
| --- | --- | --- | --- | --- | --- |
| **1. Cloudflare R2 (Private S3-Compatible Bucket)** *(Recommended)* | Free tier: 10 GB storage, 10M reads/mo, **$0 egress** | High — private bucket, scoped read-only API token in Streamlit Secrets | Low | `boto3` | Ideal for a 65 MB CSV; S3-compatible API; zero egress surprise costs; requires Cloudflare account (free tier) |
| **2. AWS S3 (Private Bucket + Read-Only IAM User)** | Very low (pennies/mo after free tier; small egress fees) | Highest enterprise standard — fine-grained IAM `s3:GetObject` policy | Low–Medium | `boto3` | Industry-standard for production portfolios; slightly more IAM setup than R2; requires AWS billing card |
| **3. Private Hugging Face Dataset Repo** | Free tier for private repos | Good — private repo + fine-grained read token in Streamlit Secrets | Very Low | `huggingface_hub` | Simplest setup without cloud-provider IAM; less conventional for enterprise supply-chain hosting |
| **4. Google Cloud Storage (Private Bucket)** | Low (pennies/mo; billing account required) | High — IAM service account JSON | Medium | `google-cloud-storage` | Enterprise-grade; heavier service-account JSON secret management than S3/R2 |
| **5. Google Drive / SharePoint** | Free | Weak for headless apps — OAuth tokens & broad scopes | High / Fragile | Provider SDK | **Not recommended** — token expiry, rate limits, brittle headless auth |

### Minimal Proposed Architecture (Not Yet Implemented)

1. Keep local `dataset/processed/cleaned_logistics.csv` loading as **Priority 1** (zero impact on local development or existing tests).
2. If the local file is absent (Streamlit Community Cloud), read private-storage credentials from `st.secrets` (or environment variables), stream the object into `io.BytesIO`, and parse via Pandas using `dtype={"Customer Zipcode": "string"}`.
3. Cache the loaded DataFrame with `@st.cache_data(max_entries=1)`.
4. **Optional privacy hardening (requires explicit approval):** Upload a column-minimized cloud copy containing only the analytical columns used by the dashboard (omitting customer names, street addresses, IDs, ZIP codes, and anomalous lat/lon), keeping the full local dataset unchanged.

---

## 7. Secrets & Environment Configuration Requirements

No real or placeholder secrets have been created. Once a storage provider is approved (e.g., S3-compatible R2 or AWS S3), configure credentials **only** inside Streamlit Community Cloud's *Secrets* panel (and locally in gitignored `.streamlit/secrets.toml` for testing if needed):

- **For Cloudflare R2 / AWS S3 (`boto3`):**
  - Endpoint URL *(required for R2; optional for AWS S3)*
  - Bucket name *(private)*
  - Object key *(e.g., path to cleaned CSV)*
  - Access Key ID *(read-only, scoped to single object/bucket)*
  - Secret Access Key *(read-only)*
  - Region *(e.g., `auto` for R2, or bucket region for AWS S3)*
- **For Hugging Face private dataset (`huggingface_hub`):**
  - Repository ID *(private)*
  - Filename
  - Read-only access token

Never commit credentials to Git, print them in logs, or include them in `README.md` or reports.

---

## 8. Deployment Configuration Checklist

- [x] GitHub repository: `https://github.com/nitin25J/Delivery-performance-delay-risk-logistics-analysis`
- [x] Branch: `main`
- [x] Entrypoint: `frontend/app.py`
- [x] Working directory: Repository root (platform default)
- [x] Python runtime selected: `3.12` (recommended)
- [x] Datasets excluded from GitHub & `.gitignore` intact
- [x] `.streamlit/secrets.toml` excluded from GitHub
- [ ] **Storage provider approved by developer** *(BLOCKER)*
- [ ] **Private bucket/repo created & read-only credentials generated** *(BLOCKER)*
- [ ] **Remote fallback loader implemented & tested (unit + local mock + cloud smoke test)** *(BLOCKER)*
- [ ] **Split/pin `requirements.txt` & `requirements-dev.txt` (if approved)**
- [ ] **Streamlit Community Cloud app created & secrets configured**
- [ ] **Post-deployment verification of all 5 pages & KPI parity**

---

## 9. Risks & Unresolved Decisions

1. **Storage Provider Choice (Decision Needed):** Cloudflare R2 vs AWS S3 vs Private Hugging Face Dataset Repo.
2. **Cloud File Scope (Decision Needed):** Upload the full `cleaned_logistics.csv` (to a strictly private bucket) vs a column-minimized derivative without customer names/streets/IDs/ZIPs/coordinates (note: local `cleaned_logistics.csv` remains untouched either way).
3. **Python `3.12` vs `3.14`:** Local tests ran on Python `3.14.0` + Pandas `3.0.1`. Deploying on Python `3.12` may install slightly different minor wheel versions unless pinned and re-tested.
4. **Dependency Hygiene:** `pytest` and `openpyxl` are currently in root `requirements.txt`; moving them to `requirements-dev.txt` requires approval.
5. **Cold-Start Latency:** Fetching a `~62.6 MB` CSV over HTTPS on cold start adds initial download time before `@st.cache_data` warms (acceptable once cached; gzip compression or Parquet could reduce transfer size later if desired).
6. **Transitive `matplotlib`/`seaborn` Import:** Currently loaded via `backend.src.eda` even though dashboard charts use Plotly. Acceptable given modest RAM, or can be lazy-imported in a future refactor.

---

## 10. Recommended Implementation Sequence (Step 2+)

1. Approve storage provider (recommended: **Cloudflare R2** private bucket, or **AWS S3** / **Hugging Face private repo**).
2. Approve whether to split `requirements.txt` / `requirements-dev.txt` and pin version ranges for Python `3.12`.
3. Approve whether to store full `cleaned_logistics.csv` privately or a no-PII column-minimized copy for cloud hosting.
4. Implement the minimal local-first + private-remote-fallback loader (preserving 100% of Phase 1–6 KPI logic and local behavior) with unit tests using mocked storage calls.
5. Commit approved Step 2 changes to `main` (zero datasets, zero secrets).
6. Configure Streamlit Community Cloud (`main`, `frontend/app.py`, Python `3.12`, Secrets) and verify live deployment across all five pages.

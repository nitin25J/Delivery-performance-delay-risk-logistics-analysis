"""Streamlit application entry point (Phase 1 foundation).

Initializes the multipage application layout and displays project overview
metadata without running analytics, calculations, or visualizations.
"""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.src.data_loader import DEFAULT_DATA_PATH, DEFAULT_PROCESSED_DATA_PATH  # noqa: E402


def main() -> None:
    """Configure and render the Streamlit landing page."""
    st.set_page_config(
        page_title="Delivery Performance & Logistics Analytics",
        page_icon="📦",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.title(
        "Delivery Performance, Delay Risk, and Logistics Efficiency Analysis "
        "in Global Supply Chain Operations"
    )
    st.caption(
        "Developer: Nitin | Completed: Phase 1 & Phase 2 | Upcoming: Phase 3 — EDA"
    )

    st.markdown(
        """
        Welcome to the Streamlit application for global supply chain logistics
        analytics. This repository currently contains the completed **Phase 1**
        (project architecture) and **Phase 2** (data understanding and cleaning)
        baseline organized into `frontend/`, `backend/`, and `dataset/`.

        Exploratory data analysis (Phase 3), visualizations, and interactive
        dashboards will be implemented in subsequent phases.
        """
    )

    st.subheader("Project Setup Status")
    raw_exists = DEFAULT_DATA_PATH.is_file()
    processed_exists = DEFAULT_PROCESSED_DATA_PATH.is_file()

    if raw_exists:
        st.success(f"Raw dataset located at `dataset/raw/{DEFAULT_DATA_PATH.name}`.")
    else:
        st.warning(
            f"Raw dataset not found at `dataset/raw/{DEFAULT_DATA_PATH.name}`. "
            "Please place the file in `dataset/raw/` locally."
        )

    if processed_exists:
        st.success(
            f"Cleaned dataset located at `dataset/processed/{DEFAULT_PROCESSED_DATA_PATH.name}`."
        )
    else:
        st.info(
            "Cleaned dataset not found locally. Run "
            "`python -m backend.src.data_cleaning` to generate it."
        )

    st.subheader("Planned Application Pages")
    st.markdown(
        """
        Use the sidebar navigation to browse the placeholder pages prepared for
        future development:

        1. **Delivery Overview** — Delivery performance summary view (planned)
        2. **Delay Risk Analysis** — Delay risk exploration view (planned)
        3. **Shipping Mode Comparison** — Shipping mode comparison view (planned)
        4. **Regional Analysis** — Regional logistics analysis view (planned)
        5. **Customer Segment Analysis** — Customer segment view (planned)
        """
    )

    with st.sidebar:
        st.header("Project Information")
        st.write("**Developer:** Nitin")
        st.write("**Completed:** Phase 1 & Phase 2")
        st.write("**Raw Dataset:** `dataset/raw/APL_Logistics.csv`")
        st.write("**Cleaned Dataset:** `dataset/processed/cleaned_logistics.csv`")


if __name__ == "__main__":
    main()

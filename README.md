<div align="center">

# 🚚 Delivery Performance, Delay Risk & Logistics Efficiency Analysis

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



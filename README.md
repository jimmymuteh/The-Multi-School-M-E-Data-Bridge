# Multi-School M&E Data Hygiene & Consolidation Pipeline

**An automated Python pipeline that transforms messy, multi-school field submissions into a single, audit-ready master dataset and live executive dashboard.**

## 1. The Operational Problem
Education NGOs, county offices, and donor-funded programs often rely on manual Excel/CSV submissions from dozens of schools with varying levels of digital literacy and connectivity. 

Before any analysis or AI reporting can happen, M&E teams lose **10–15 hours per reporting cycle** manually fixing:
- Inconsistent column headers and date formats across school files.
- Duplicate student IDs or missing attendance/assessment entries.
- Out-of-range scores and spelling mismatches in school or grade names.

## 2. The Solution (Data Infrastructure)
A lightweight, zero-subscription Python pipeline (`pandas` + `openpyxl`) paired with a `Streamlit` dashboard that:
1. **Ingests** 50+ raw, inconsistently formatted school Excel files in one batch.
2. **Validates & Cleans** records automatically (standardizing naming, stripping duplicates, imputing/flagging missing fields).
3. **Quarantines Errors** into a dedicated `error_log.xlsx` sheet so M&E officers can follow up with specific schools in minutes—without corrupting the master dataset.
4. **Outputs** a donor-ready master workbook and refreshes a visual KPI dashboard tracking enrollment, dropout risk, and competency trends.

## 3. Impact & Value
- **Time Saved:** Reduces multi-school monthly consolidation from days of manual copy-pasting to under 60 seconds.
- **Audit Readiness:** 100% traceability—every flagged or dropped row is logged with the exact school name, row number, and reason.
- **Zero SaaS Overhead:** Runs locally or on free/open-source cloud infrastructure; no expensive enterprise licenses required.

## 4. Tech Stack & Architecture
- **Data Processing:** Python (`pandas`, `numpy`, `openpyxl`)
- **Validation Rules:** Custom schema checks for required fields, valid score ranges, and duplicate ID detection
- **Visualization:** Streamlit (interactive filterable dashboard by region, school, and grade)

![Multi-School M&E Data Bridge Streamlit Dashboard](assets/streamlit-dashboard.png)
![Before and After Error Log Quarantine](assets/before-after-error-log.png)

## 5. Sample Data & Live Demo
- **Live Dashboard:** [- **Live Dashboard:** [Open Multi-School M&E Data Bridge](https://the-multi-school-m-e-data-bridge-dgwlc8cyzhjf5n5ejruppp.streamlit.app/)]
- **Note on Privacy:** All sample datasets in `/data/raw_sample/` are 100% synthetic (anonymized mock data modeling realistic rural and urban school submissions).
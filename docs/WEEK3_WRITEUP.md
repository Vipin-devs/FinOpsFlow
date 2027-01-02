# FinOpsFlow – Week 3 Progress Report (24 Dec – 30 Dec 2026)

**Author:** Vipin Yadav (`vipin-yadav` branch)  
**Project:** FinOpsFlow – Multi-Cloud Cost Intelligence & Unit Economics Engine

---

## 1. Key Deliverables Completed
- **Interactive Dashboard Enhancements (`app.py`):**
  - Added anomaly severity multi-select filters alongside cloud provider filters.
  - Added a cross-cloud service category spend bar chart for unit economics comparisons.
  - Added a **Download Filtered Anomalies (CSV)** button for offline reporting.
- **30-Day Cloud Budget Forecasting Engine (`src/analytics/budget_forecast.py`):**
  - Computed average daily spend, projected 30-day run-rate, and budget utilization (%) per cloud provider from `mart_daily_cloud_spend`.
  - Classified providers as `WITHIN_BUDGET` or `OVER_BUDGET` and exported structured payloads to `data/processed/budget_forecast.json`.
- **Pipeline Orchestration Update (`run_pipeline.py`):**
  - Integrated Step 8 (`Budget Forecast & Utilization`) into the one-command end-to-end runner.

---

## 2. Week 4 Carry-Over Completed (31 Dec – 1 Jan)
- Embedded the 30-day budget forecast table and overrun warning alerts directly into `app.py`.
- Added automated unit verification tests in `tests/test_budget_forecast.py`.

---

## 3. Team Status & Next Steps
- **Commit Check:** `Vipin Yadav` (lead branch) is continuously updated; teammates reminded to push individual contributions to meet the 20-day SOC criteria.
- **Next:** Update `README.md` with final setup instructions, architecture overview, and pipeline usage for final submission (`25 Jan – 31 Jan 2027`).
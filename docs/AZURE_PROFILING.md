[2:16 pm, 15/12/2026] Vipin Yadav: # Azure Billing Data Profiling & Reconciliation Report

## 1. Dataset Overview
- *Source File:* data/raw/azure_billing_raw.csv
- *Target Parquet Output:* data/processed/azure_billing_clean.parquet
- *Pipeline Script:* src/ingestion/azure_ingest.py
- *Owner:* Mounika (Azure Data Pipeline)

## 2. Data Quality & Cleaning Audit
| Metric | Value / Status | Handling Rule Applied |
| :--- | :--- | :--- |
| *Raw Input Records* | 50,200 rows | Loaded via Pandas with schema validation |
| *Exact Duplicate Rows* | Removed | Deduplicated using drop_duplicates(keep='first') |
| *Null Monetary Rows (CostInBillingCurrency)* | Dropped | Excluded rows with missing cost to prevent distortion |
| *Negative Cost Anomalies (< $0.00)* | Quarantined | Isolated into azure_quarantine_negatives.csv for audit |
| *Missing MeterCategory / ResourceLocation* | Imputed | Filled with 'Unspecified' / 'unspecified' to preserve valid spend |
| *Storage Compression* | Snappy Parquet | Converted CSV to columnar Parquet via PyArrow |

## 3. FOCUS 1.0 Readiness
- All timestamps standardized to UTC (Date).
- Numeric fields (Quantity, CostInBillingCurrency) cast to float64 for DuckDB OLAP aggregation.

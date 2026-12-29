# FinOpsFlow: Cloud Cost Intelligence & Unit Economics Engine

An end-to-end FinOps and Cloud Cost Analytics system built from scratch for the Infotact Solutions Data Analytics Internship.

## Project Modules
1. **FOCUS Standardization Engine:** Python & Apache Arrow pipeline normalizing AWS CUR and Azure billing files into the FinOps FOCUS 1.0 schema.
2. **High-Speed OLAP Database:** Local analytical warehouse using DuckDB for fast multi-million row cost aggregations.
3. **Unit Economics Pipeline:** dbt SQL models joining normalized cloud costs with Daily Active Users (DAU) to compute Cost per Unit.
4. **Financial Intelligence & Anomaly Detection:** Spend breakdown visualizations (Sankey & Waterfall) and Isolation Forest cost-spike alerts.
## Azure Billing Ingestion

The Azure ingestion module processes raw Azure billing data
and generates a cleaned Parquet file.

### Input File
data/raw/azure_billing_raw.csv

### Output File
data/processed/azure_billing_clean.parquet

### Run the Ingestion

```powershell
python src/ingestion/azure_ingest.py

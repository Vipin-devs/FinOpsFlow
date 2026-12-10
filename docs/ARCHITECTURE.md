# FinOpsFlow System Architecture

## End-to-End Data Flow
1. **Raw Ingestion Layer (`src/ingestion/`):** Ingests raw AWS Cost & Usage Reports (CUR) and Azure billing CSV/Parquet files, profiles missing/invalid values, and converts clean raw records into compressed Parquet format inside `data/processed/`.
2. **FOCUS 1.0 Normalization Layer (`src/normalization/`):** Maps vendor-specific billing fields (such as AWS `lineItem/UnblendedCost` and Azure `CostInBillingCurrency`) into the standardized FinOps FOCUS 1.0 schema (`EffectiveCost`, `BilledCost`, `ServiceCategory`, `ChargePeriodStart`).
3. **High-Speed OLAP Storage (`src/database/`):** Loads standardized Parquet datasets into a local DuckDB analytical warehouse (`finopsflow.duckdb`) for fast multi-million row aggregations.
4. **Unit Economics Pipeline (`dbt/`):** Joins standardized cloud infrastructure costs with Daily Active Users (DAU) operational data to allocate shared compute/database costs and compute `cost_per_unit` and `cost_per_premium_user`.
5. **Financial Intelligence & Anomaly Detection (`src/anomaly/` & Dashboard):** Visualizes spend breakdowns via Waterfall and Sankey charts and runs Isolation Forest on daily spend to trigger webhook alerts on unexpected spikes.
# FinOpsFlow Team Work Distribution & Branch Policy (Batch-24)

## Team Roster & GitHub Branch Allocation
- **Repository:** `https://github.com/Vipin-devs/FinOpsFlow`
- **Base Branch:** `main` (Protected integration branch; merged by Team Lead)

| Member | Role | Dedicated Branch | Week 1–2 Deliverables |
| :--- | :--- | :--- | :--- |
| Vipin Yadav | Team Lead & Data/OLAP Architect | `vipin-yadav` | Architecture docs, dataset generator, AWS CUR cleaning & Parquet pipeline, DuckDB warehouse setup & SQL validation. |
| Mounika | Data Engineer (Azure & Profiling) | `intern-mounika` | Azure billing dataset profiling, missing-value & duplicate treatment, Azure Parquet ingestion pipeline. |
| Ananya | FinOps Schema Engineer | `intern-ananya` | FOCUS 1.0 mapping specification, AWS-to-FOCUS & Azure-to-FOCUS normalization scripts, EC2 vs VM audit. |
| Bhaskar | Analytics Engineer (dbt) | `intern-bhaskar` | dbt-duckdb configuration, staging models, unified daily/account/service mart models, and schema tests. |
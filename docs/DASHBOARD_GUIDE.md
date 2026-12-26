# FinOpsFlow Dashboard Guide (Week 3 Starter)

## Overview
FinOpsFlow consolidates AWS CUR and Azure billing records into a unified FOCUS 1.0 schema (`EffectiveCost`, `ServiceCategory`, `SkuId`, `BillingCurrency`) so teams can inspect cloud spend and unit economics.

## Pipeline Flow
1. Raw billing ingestion (AWS CUR and Azure billing datasets)
2. DuckDB warehouse loading and FOCUS 1.0 normalization (`fact_focus_billing`)
3. dbt transformations, anomaly checks, and alerting
4. Interactive dashboard review (Streamlit / BI views)

## How to Read Key Views
- **Total & Daily Spend:** Track overall cloud burn and spot sudden day-over-day jumps.
- **Service Category Breakdown:** Compare compute, storage, database, and networking shares across providers.
- **Reconciliation Notes:** Cross-check normalized totals against source billing exports before sharing executive summaries.

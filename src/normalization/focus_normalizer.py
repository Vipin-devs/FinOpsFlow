"""
focus_normalizer.py
Week 2 Multi-Cloud Normalization Engine:
Transforms raw_aws_cur and raw_azure_billing tables inside DuckDB
into a unified FinOps FOCUS 1.0 schema table (fact_focus_billing),
performs cross-cloud service category mapping, and audits monetary reconciliation.
"""

import os
import duckdb

DB_PATH = os.path.join("data", "finops_warehouse.duckdb")


def run_focus_normalization() -> None:
    if not os.path.exists(DB_PATH):
        raise FileNotFoundError(
            f"DuckDB database not found at {DB_PATH}. Run src/database/setup_duckdb.py first."
        )

    print(f"Connecting to DuckDB warehouse at: {DB_PATH}")
    con = duckdb.connect(DB_PATH)

    # 1. Create unified FOCUS 1.0 table combining AWS CUR and Azure Billing
    con.execute("""
        CREATE OR REPLACE TABLE fact_focus_billing AS
        SELECT
            "identity/LineItemId" AS ChargeId,
            'AWS' AS ProviderName,
            CAST("lineItem/UsageAccountId" AS VARCHAR) AS BillingAccountId,
            CAST("lineItem/UsageStartDate" AS TIMESTAMP) AS ChargePeriodStart,
            CAST("lineItem/UsageEndDate" AS TIMESTAMP) AS ChargePeriodEnd,
            "lineItem/ProductCode" AS ServiceName,
            CASE "lineItem/ProductCode"
                WHEN 'AmazonEC2' THEN 'Compute'
                WHEN 'AmazonRDS' THEN 'Database'
                WHEN 'AmazonS3' THEN 'Storage'
                WHEN 'AWSLambda' THEN 'Serverless'
                WHEN 'AmazonEKS' THEN 'Containers'
                ELSE 'Other'
            END AS ServiceCategory,
            "lineItem/UsageType" AS ResourceType,
            LOWER(COALESCE("product/region", 'unspecified')) AS RegionName,
            CAST("lineItem/UsageAmount" AS DOUBLE) AS ConsumedQuantity,
            CAST("lineItem/UnblendedCost" AS DOUBLE) AS BilledCost,
            CAST(COALESCE("lineItem/BlendedCost", "lineItem/UnblendedCost") AS DOUBLE) AS EffectiveCost,
            "lineItem/CurrencyCode" AS BillingCurrency
        FROM raw_aws_cur

        UNION ALL

        SELECT
            'az-li-' || LPAD(CAST(ROW_NUMBER() OVER () AS VARCHAR), 7, '0') AS ChargeId,
            'Azure' AS ProviderName,
            CAST(SubscriptionId AS VARCHAR) AS BillingAccountId,
            CAST(Date AS TIMESTAMP) AS ChargePeriodStart,
            CAST(Date AS TIMESTAMP) + INTERVAL 1 DAY AS ChargePeriodEnd,
            MeterCategory AS ServiceName,
            CASE MeterCategory
                WHEN 'Virtual Machines' THEN 'Compute'
                WHEN 'Azure Database for PostgreSQL' THEN 'Database'
                WHEN 'Storage' THEN 'Storage'
                WHEN 'Azure Kubernetes Service' THEN 'Containers'
                WHEN 'Virtual Network' THEN 'Networking'
                ELSE 'Other'
            END AS ServiceCategory,
            MeterSubCategory AS ResourceType,
            LOWER(COALESCE(ResourceLocation, 'unspecified')) AS RegionName,
            CAST(Quantity AS DOUBLE) AS ConsumedQuantity,
            CAST(CostInBillingCurrency AS DOUBLE) AS BilledCost,
            CAST(CostInBillingCurrency AS DOUBLE) AS EffectiveCost,
            BillingCurrency AS BillingCurrency
        FROM raw_azure_billing;
    """)

    # 2. Financial Reconciliation Audit (Source Tables vs. Unified FOCUS Table)
    source_sum = con.execute("""
        SELECT
            ROUND(
                (SELECT SUM("lineItem/UnblendedCost") FROM raw_aws_cur) +
                (SELECT SUM(CostInBillingCurrency) FROM raw_azure_billing),
                2
            );
    """).fetchone()[0]

    focus_stats = con.execute("""
        SELECT
            COUNT(*) AS total_rows,
            ROUND(SUM(BilledCost), 2) AS total_billed_cost,
            ROUND(SUM(EffectiveCost), 2) AS total_effective_cost
        FROM fact_focus_billing;
    """).fetchone()

    variance = round(source_sum - focus_stats[1], 4)

    print("\n--- FOCUS 1.0 NORMALIZATION & RECONCILIATION AUDIT ---")
    print(f"Unified FOCUS Rows         : {focus_stats[0]:,}")
    print(f"Source Multi-Cloud Sum     : ${source_sum:,.2f}")
    print(f"FOCUS BilledCost Sum       : ${focus_stats[1]:,.2f}")
    print(f"FOCUS EffectiveCost Sum    : ${focus_stats[2]:,.2f}")
    print(f"Reconciliation Variance    : ${variance:,.4f}")

    # 3. Cross-Cloud Spend Breakdown by FOCUS ServiceCategory
    print("\n--- UNIFIED SPEND BY FOCUS SERVICE CATEGORY ---")
    category_rows = con.execute("""
        SELECT
            ProviderName,
            ServiceCategory,
            COUNT(*) AS line_items,
            ROUND(SUM(BilledCost), 2) AS billed_usd
        FROM fact_focus_billing
        GROUP BY 1, 2
        ORDER BY ProviderName, billed_usd DESC;
    """).fetchall()

    for row in category_rows:
        print(f"  {row[0]:<6} | {row[1]:<12} | Items: {row[2]:>6,} | Billed: ${row[3]:>10,.2f}")

    con.close()
    print("\nFOCUS 1.0 normalization completed successfully.")


if __name__ == "__main__":
    run_focus_normalization()
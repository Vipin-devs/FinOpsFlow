"""
setup_duckdb.py
Week 1 OLAP Warehouse Setup:
Creates a local DuckDB analytical database (data/finops_warehouse.duckdb),
loads cleaned AWS CUR and Azure billing Parquet files into raw_warehouse tables,
and runs initial SQL aggregation & reconciliation checks.
"""

import os
import duckdb

AWS_PARQUET = os.path.join("data", "processed", "aws_cur_clean.parquet")
AZURE_PARQUET = os.path.join("data", "processed", "azure_billing_clean.parquet")
DB_PATH = os.path.join("data", "finops_warehouse.duckdb")


def setup_warehouse() -> None:
    if not os.path.exists(AWS_PARQUET) or not os.path.exists(AZURE_PARQUET):
        raise FileNotFoundError(
            "Cleaned Parquet files missing in data/processed/. Run aws_ingest.py and azure_ingest.py first."
        )

    print(f"Connecting to DuckDB OLAP database at: {DB_PATH}")
    con = duckdb.connect(DB_PATH)

    # 1. Load cleaned Parquet files into DuckDB tables
    con.execute(f"""
        CREATE OR REPLACE TABLE raw_aws_cur AS
        SELECT * FROM read_parquet('{AWS_PARQUET}');
    """)

    con.execute(f"""
        CREATE OR REPLACE TABLE raw_azure_billing AS
        SELECT * FROM read_parquet('{AZURE_PARQUET}');
    """)

    # 2. Verify row counts and total spend reconciliation via SQL
    aws_stats = con.execute("""
        SELECT COUNT(*) AS row_count, ROUND(SUM("lineItem/UnblendedCost"), 2) AS total_spend
        FROM raw_aws_cur;
    """).fetchone()

    azure_stats = con.execute("""
        SELECT COUNT(*) AS row_count, ROUND(SUM(CostInBillingCurrency), 2) AS total_spend
        FROM raw_azure_billing;
    """).fetchone()

    print("\n--- DUCKDB WAREHOUSE RECONCILIATION ---")
    print(f"AWS CUR Table   : {aws_stats[0]:,} rows | Total Spend: ${aws_stats[1]:,.2f}")
    print(f"Azure Table     : {azure_stats[0]:,} rows | Total Spend: ${azure_stats[1]:,.2f}")

    # 3. Initial SQL Aggregation Query: Top AWS Services by Spend
    print("\n--- TOP 5 AWS SERVICES BY SPEND ---")
    top_aws = con.execute("""
        SELECT
            "lineItem/ProductCode" AS service,
            COUNT(*) AS usage_records,
            ROUND(SUM("lineItem/UnblendedCost"), 2) AS total_cost_usd
        FROM raw_aws_cur
        GROUP BY 1
        ORDER BY total_cost_usd DESC
        LIMIT 5;
    """).fetchall()
    for row in top_aws:
        print(f"  {row[0]:<15} | Records: {row[1]:>6,} | Spend: ${row[2]:>10,.2f}")

    # 4. Initial SQL Aggregation Query: Top Azure Meter Categories by Spend
    print("\n--- TOP 5 AZURE CATEGORIES BY SPEND ---")
    top_azure = con.execute("""
        SELECT
            MeterCategory AS category,
            COUNT(*) AS usage_records,
            ROUND(SUM(CostInBillingCurrency), 2) AS total_cost_usd
        FROM raw_azure_billing
        GROUP BY 1
        ORDER BY total_cost_usd DESC
        LIMIT 5;
    """).fetchall()
    for row in top_azure:
        print(f"  {row[0]:<30} | Records: {row[1]:>6,} | Spend: ${row[2]:>10,.2f}")

    con.close()
    print("\nDuckDB OLAP setup and initial SQL verification completed successfully.")


if __name__ == "__main__":
    setup_warehouse()
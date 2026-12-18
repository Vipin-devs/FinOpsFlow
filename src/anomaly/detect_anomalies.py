"""
detect_anomalies.py
Week 2/3 Anomaly Detection Engine:
Reads daily aggregated spend from DuckDB (mart_daily_cloud_spend),
detects unexpected cost spikes using Z-score and rolling baseline thresholds,
and saves flagged anomalies into a DuckDB table (fact_cost_anomalies).
"""

import os
import duckdb
import pandas as pd

DB_PATH = os.path.join("data", "finops_warehouse.duckdb")


def detect_spend_anomalies(z_threshold: float = 2.0) -> None:
    if not os.path.exists(DB_PATH):
        raise FileNotFoundError(
            f"DuckDB database not found at {DB_PATH}. Run setup_duckdb.py and dbt run first."
        )

    con = duckdb.connect(DB_PATH)

    # 1. Load daily spend grouped by date, provider, and service category
    query = """
        SELECT
            charge_date,
            provider_name,
            service_category,
            SUM(total_billed_cost_usd) AS daily_spend_usd
        FROM mart_daily_cloud_spend
        GROUP BY 1, 2, 3
        ORDER BY 1, 2, 3
    """
    df = con.execute(query).df()

    if df.empty:
        print("No data found in mart_daily_cloud_spend.")
        con.close()
        return

    # 2. Compute baseline mean & std dev per (provider_name, service_category)
    stats = df.groupby(["provider_name", "service_category"])["daily_spend_usd"].agg(
        baseline_mean="mean", baseline_std="std"
    ).reset_index()

    df = df.merge(stats, on=["provider_name", "service_category"], how="left")
    df["baseline_std"] = df["baseline_std"].replace(0, pd.NA)
    df["z_score"] = ((df["daily_spend_usd"] - df["baseline_mean"]) / df["baseline_std"]).fillna(0.0)
    df["is_anomaly"] = df["z_score"].abs() >= z_threshold

    anomalies = df[df["is_anomaly"]].copy()
    anomalies["severity"] = anomalies["z_score"].apply(
        lambda z: "HIGH" if abs(z) >= 3.0 else "MEDIUM"
    )

    # 3. Persist flagged anomalies back to DuckDB
    con.execute("CREATE OR REPLACE TABLE fact_cost_anomalies AS SELECT * FROM anomalies")

    print("\n--- FINOPS COST ANOMALY DETECTION SUMMARY ---")
    print(f"Total Daily Series Analyzed : {len(df):,}")
    print(f"Anomalies Flagged (|Z|>={z_threshold}) : {len(anomalies):,}")

    if not anomalies.empty:
        print("\nTop Flagged Spikes:")
        top_anomalies = anomalies.sort_values(by="z_score", ascending=False).head(5)
        for _, row in top_anomalies.iterrows():
            print(
                f"  {row['charge_date']} | {row['provider_name']:<5} | {row['service_category']:<11} | "
                f"Spend: ${row['daily_spend_usd']:>8,.2f} | Avg: ${row['baseline_mean']:>7,.2f} | "
                f"Z: {row['z_score']:>5.2f} | {row['severity']}"
            )

    con.close()
    print("\nAnomaly table 'fact_cost_anomalies' saved successfully in DuckDB.")


if __name__ == "__main__":
    detect_spend_anomalies(z_threshold=2.0)
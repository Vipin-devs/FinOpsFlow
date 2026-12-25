"""
budget_forecast.py
Week 3 Analytics Module:
Calculates daily average spend, projected 30-day monthly run-rate,
and budget variance alerts per cloud provider from DuckDB.
"""

import json
import os
import duckdb

DB_PATH = os.path.join("data", "finops_warehouse.duckdb")
OUT_JSON = os.path.join("data", "processed", "budget_forecast.json")

# Configurable monthly budgets (USD)
MONTHLY_BUDGETS = {
    "AWS": 25000.00,
    "Azure": 25000.00,
}


def run_budget_forecast() -> None:
    if not os.path.exists(DB_PATH):
        raise FileNotFoundError(f"DuckDB not found at {DB_PATH}. Run run_pipeline.py first.")

    con = duckdb.connect(DB_PATH, read_only=True)
    rows = con.execute("""
        SELECT
            provider_name,
            COUNT(DISTINCT charge_date) AS active_days,
            ROUND(SUM(total_billed_cost_usd), 2) AS total_spend_usd
        FROM mart_daily_cloud_spend
        GROUP BY 1
        ORDER BY 1
    """).fetchall()
    con.close()

    results = []
    print("\n--- FINOPS MONTHLY BUDGET FORECAST (30-DAY RUN RATE) ---")
    for provider, active_days, total_spend in rows:
        avg_daily = total_spend / max(active_days, 1)
        projected_30d = round(avg_daily * 30, 2)
        budget = MONTHLY_BUDGETS.get(provider, 25000.00)
        utilization_pct = round((projected_30d / budget) * 100, 2)
        status = "OVER_BUDGET" if projected_30d > budget else "WITHIN_BUDGET"

        results.append({
            "provider": provider,
            "active_days": int(active_days),
            "total_spend_usd": float(total_spend),
            "avg_daily_spend_usd": round(avg_daily, 2),
            "projected_30d_usd": projected_30d,
            "monthly_budget_usd": budget,
            "utilization_pct": utilization_pct,
            "status": status,
        })

        print(
            f"  {provider:<6} | Days: {active_days:>2} | Total: ${total_spend:>10,.2f} | "
            f"Projected 30d: ${projected_30d:>10,.2f} | Budget: ${budget:>9,.2f} | "
            f"Util: {utilization_pct:>6.2f}% | {status}"
        )

    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump({"forecasts": results}, f, indent=2)

    print(f"\nSaved budget forecast summary to: {OUT_JSON}")


if __name__ == "__main__":
    run_budget_forecast()
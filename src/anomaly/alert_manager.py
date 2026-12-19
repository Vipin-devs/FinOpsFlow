"""
alert_manager.py
Reads flagged cost anomalies from DuckDB (fact_cost_anomalies),
generates a structured JSON webhook payload (ready for Slack/Teams/Email),
and writes a summary Markdown alert report for FinOps review.
"""

import json
import os
from datetime import datetime
import duckdb

DB_PATH = os.path.join("data", "finops_warehouse.duckdb")
JSON_OUT = os.path.join("data", "processed", "anomaly_alerts.json")
REPORT_OUT = os.path.join("docs", "ANOMALY_ALERTS_REPORT.md")


def generate_alerts() -> None:
    if not os.path.exists(DB_PATH):
        raise FileNotFoundError(
            f"DuckDB database not found at {DB_PATH}. Run detect_anomalies.py first."
        )

    con = duckdb.connect(DB_PATH)
    tables = [t[0] for t in con.execute("SHOW TABLES").fetchall()]
    if "fact_cost_anomalies" not in tables:
        con.close()
        raise RuntimeError(
            "Table 'fact_cost_anomalies' not found. Run src/anomaly/detect_anomalies.py first."
        )

    rows = con.execute("""
        SELECT
            CAST(charge_date AS VARCHAR) AS charge_date,
            provider_name,
            service_category,
            ROUND(daily_spend_usd, 2) AS daily_spend_usd,
            ROUND(baseline_mean, 2) AS baseline_mean_usd,
            ROUND(z_score, 2) AS z_score,
            severity
        FROM fact_cost_anomalies
        ORDER BY ABS(z_score) DESC
    """).fetchall()
    con.close()

    alerts = [
        {
            "charge_date": r[0],
            "provider": r[1],
            "service_category": r[2],
            "daily_spend_usd": float(r[3]),
            "baseline_mean_usd": float(r[4]),
            "z_score": float(r[5]),
            "severity": r[6],
        }
        for r in rows
    ]

    os.makedirs(os.path.dirname(JSON_OUT), exist_ok=True)
    os.makedirs(os.path.dirname(REPORT_OUT), exist_ok=True)

    payload = {
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "total_alerts": len(alerts),
        "high_severity": sum(1 for a in alerts if a["severity"] == "HIGH"),
        "medium_severity": sum(1 for a in alerts if a["severity"] == "MEDIUM"),
        "alerts": alerts,
    }

    with open(JSON_OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    lines = [
        "# FinOpsFlow – Automated Cost Anomaly Alert Report",
        "",
        f"- **Generated At:** {payload['generated_at']}",
        f"- **Total Anomalies Flagged:** {payload['total_alerts']}",
        f"- **High Severity (|Z| >= 3.0):** {payload['high_severity']}",
        f"- **Medium Severity (2.0 <= |Z| < 3.0):** {payload['medium_severity']}",
        "",
        "## Flagged Spikes",
        "| Date | Provider | Service Category | Daily Spend ($) | Baseline Avg ($) | Z-Score | Severity |",
        "| :--- | :--- | :--- | :---: | :---: | :---: | :--- |",
    ]

    for a in alerts[:15]:
        lines.append(
            f"| {a['charge_date']} | {a['provider']} | {a['service_category']} | "
            f"${a['daily_spend_usd']:,.2f} | ${a['baseline_mean_usd']:,.2f} | "
            f"{a['z_score']:.2f} | {a['severity']} |"
        )

    with open(REPORT_OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print(f"Saved JSON alert payload to : {JSON_OUT}")
    print(f"Saved Markdown report to    : {REPORT_OUT}")
    print(f"Total alerts generated      : {len(alerts)} (HIGH: {payload['high_severity']}, MEDIUM: {payload['medium_severity']})")


if __name__ == "__main__":
    generate_alerts()
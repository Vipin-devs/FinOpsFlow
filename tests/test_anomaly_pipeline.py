"""
test_anomaly_pipeline.py
Automated verification tests for the FinOpsFlow anomaly detection
and alerting outputs (DuckDB table, JSON payload, and Markdown report).
"""

import json
import os
import duckdb

DB_PATH = os.path.join("data", "finops_warehouse.duckdb")
JSON_OUT = os.path.join("data", "processed", "anomaly_alerts.json")
REPORT_OUT = os.path.join("docs", "ANOMALY_ALERTS_REPORT.md")


def test_anomaly_table_exists_and_valid() -> None:
    assert os.path.exists(DB_PATH), "DuckDB warehouse file not found."
    con = duckdb.connect(DB_PATH)
    tables = [t[0] for t in con.execute("SHOW TABLES").fetchall()]
    assert "fact_cost_anomalies" in tables, "Table 'fact_cost_anomalies' is missing."

    row_count = con.execute("SELECT COUNT(*) FROM fact_cost_anomalies").fetchone()[0]
    assert row_count > 0, "No anomalies found in fact_cost_anomalies."

    invalid_severity = con.execute("""
        SELECT COUNT(*) FROM fact_cost_anomalies
        WHERE severity NOT IN ('HIGH', 'MEDIUM')
    """).fetchone()[0]
    assert invalid_severity == 0, "Unexpected severity labels found."
    con.close()
    print(f"[PASS] DuckDB table check passed ({row_count} flagged anomalies).")


def test_alert_outputs_generated() -> None:
    assert os.path.exists(JSON_OUT), f"JSON alert payload missing at {JSON_OUT}."
    with open(JSON_OUT, "r", encoding="utf-8") as f:
        payload = json.load(f)

    assert "total_alerts" in payload and "alerts" in payload, "Invalid JSON payload schema."
    assert payload["total_alerts"] == len(payload["alerts"]), "Alert count mismatch in JSON."
    assert os.path.exists(REPORT_OUT), f"Markdown report missing at {REPORT_OUT}."
    print(f"[PASS] Alert JSON & Markdown report verified ({payload['total_alerts']} alerts).")


if __name__ == "__main__":
    test_anomaly_table_exists_and_valid()
    test_alert_outputs_generated()
    print("\nAll FinOps anomaly pipeline tests passed successfully!")
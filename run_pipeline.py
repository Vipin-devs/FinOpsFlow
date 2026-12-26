"""
run_pipeline.py
End-to-end orchestration runner for FinOpsFlow.
Executes:
  1. DuckDB Warehouse Setup
  2. FOCUS 1.0 Normalization & Reconciliation
  3. dbt Run & Schema Tests
  4. Z-Score Cost Anomaly Detection
  5. Automated Alert Generation (JSON + Markdown)
  6. Pipeline Unit Verification Tests
"""

import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PYTHON = sys.executable


def run_step(title: str, command: list[str], cwd: Path = ROOT) -> None:
    print(f"\n{'=' * 60}")
    print(f"[STEP] {title}")
    print(f"{'=' * 60}")
    start = time.time()
    result = subprocess.run(command, cwd=cwd)
    elapsed = time.time() - start

    if result.returncode != 0:
        print(f"\n[FAILED] {title} exited with code {result.returncode}")
        sys.exit(result.returncode)
    print(f"[DONE] {title} completed in {elapsed:.2f}s")


def main() -> None:
    overall_start = time.time()
    print("Starting FinOpsFlow End-to-End Pipeline...")

    steps = [
        ("1. Setup DuckDB Warehouse", [PYTHON, "src/database/setup_duckdb.py"], ROOT),
        ("2. FOCUS 1.0 Normalization", [PYTHON, "src/normalization/focus_normalizer.py"], ROOT),
        ("3. dbt Run (Staging & Marts)", [PYTHON, "-m", "dbt.cli.main", "run", "--profiles-dir", "."], ROOT / "dbt"),
        ("4. dbt Schema Tests", [PYTHON, "-m", "dbt.cli.main", "test", "--profiles-dir", "."], ROOT / "dbt"),
        ("5. Anomaly Detection Engine", [PYTHON, "src/anomaly/detect_anomalies.py"], ROOT),
        ("6. Alert Manager (JSON + MD)", [PYTHON, "src/anomaly/alert_manager.py"], ROOT),
        ("7. Anomaly Pipeline Unit Tests", [PYTHON, "tests/test_anomaly_pipeline.py"], ROOT),
        ("8. Budget Forecast & Utilization", [PYTHON, "src/analytics/budget_forecast.py"], ROOT),
    ]

    for title, cmd, work_dir in steps:
        run_step(title, cmd, cwd=work_dir)

    total_time = time.time() - overall_start
    print(f"\n{'=' * 60}")
    print(f"FinOpsFlow pipeline completed successfully in {total_time:.2f}s!")
    print("Launch dashboard with: streamlit run app.py")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    main()
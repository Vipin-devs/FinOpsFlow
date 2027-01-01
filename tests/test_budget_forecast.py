"""
test_budget_forecast.py
Unit verification tests for the FinOpsFlow 30-day cloud budget forecast module.
Checks JSON artifact existence, required fields, numeric integrity, and status labels.
"""

import json
import os

FORECAST_JSON = os.path.join("data", "processed", "budget_forecast.json")
REQUIRED_KEYS = {
    "provider",
    "active_days",
    "total_spend_usd",
    "avg_daily_spend_usd",
    "projected_30d_usd",
    "monthly_budget_usd",
    "utilization_pct",
    "status",
}
VALID_STATUSES = {"WITHIN_BUDGET", "OVER_BUDGET"}


def test_budget_forecast_artifact() -> None:
    assert os.path.exists(FORECAST_JSON), f"Missing forecast file: {FORECAST_JSON}"

    with open(FORECAST_JSON, "r", encoding="utf-8") as f:
        payload = json.load(f)

    assert "forecasts" in payload and isinstance(payload["forecasts"], list)
    assert len(payload["forecasts"]) > 0, "Forecast list should not be empty."

    for entry in payload["forecasts"]:
        missing = REQUIRED_KEYS - set(entry.keys())
        assert not missing, f"Missing keys in forecast entry: {missing}"
        assert entry["active_days"] > 0, f"Invalid active_days for {entry['provider']}"
        assert entry["monthly_budget_usd"] > 0, f"Invalid budget for {entry['provider']}"
        assert entry["utilization_pct"] >= 0, f"Negative utilization for {entry['provider']}"
        assert entry["status"] in VALID_STATUSES, f"Unexpected status: {entry['status']}"

    print(f"[PASS] Verified {len(payload['forecasts'])} cloud provider budget forecasts.")


if __name__ == "__main__":
    test_budget_forecast_artifact()
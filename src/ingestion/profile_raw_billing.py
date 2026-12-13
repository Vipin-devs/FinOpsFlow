"""
profile_raw_billing.py
Profiles raw AWS CUR and Azure billing CSV files in data/raw/
and generates a structured Markdown report in docs/DATA_PROFILING.md
without modifying the original raw files.
"""

import os
import pandas as pd

RAW_AWS_PATH = os.path.join("data", "raw", "aws_cur_raw.csv")
RAW_AZURE_PATH = os.path.join("data", "raw", "azure_billing_raw.csv")
REPORT_PATH = os.path.join("docs", "DATA_PROFILING.md")


def profile_dataframe(df: pd.DataFrame, dataset_name: str, cost_col: str, id_col: str | None = None) -> str:
    """Compute profiling metrics for a raw billing DataFrame."""
    total_rows = len(df)
    exact_duplicates = int(df.duplicated().sum())
    id_duplicates = int(df.duplicated(subset=[id_col]).sum()) if id_col and id_col in df.columns else exact_duplicates

    # Numeric cost checks
    cost_series = pd.to_numeric(df[cost_col], errors="coerce")
    null_costs = int(cost_series.isna().sum())
    negative_costs = int((cost_series < 0).sum())
    zero_costs = int((cost_series == 0).sum())
    raw_total_spend = float(cost_series.sum(skipna=True))

    lines = [
        f"## {dataset_name}",
        f"- **Total Raw Rows:** {total_rows:,}",
        f"- **Total Columns:** {len(df.columns)}",
        f"- **Exact Duplicate Rows:** {exact_duplicates:,}",
        f"- **Duplicate Record IDs:** {id_duplicates:,}",
        f"- **Missing (`NaN`) Cost Rows (`{cost_col}`):** {null_costs:,} ({(null_costs / total_rows) * 100:.2f}%)",
        f"- **Negative Cost Rows (`< 0`):** {negative_costs:,}",
        f"- **Zero Cost Rows (`== 0`):** {zero_costs:,}",
        f"- **Unreconciled Raw Monetary Sum (`{cost_col}`):** ${raw_total_spend:,.2f}",
        "",
        "### Column-Level Schema & Null Breakdown",
        "| Column Name | Data Type | Null Count | Null % | Sample Value |",
        "| :--- | :--- | ---: | ---: | :--- |",
    ]

    for col in df.columns:
        dtype = str(df[col].dtype)
        null_cnt = int(df[col].isna().sum())
        null_pct = (null_cnt / total_rows) * 100
        non_null_vals = df[col].dropna()
        sample_val = str(non_null_vals.iloc[0]) if len(non_null_vals) > 0 else "NULL"
        lines.append(f"| `{col}` | `{dtype}` | {null_cnt:,} | {null_pct:.2f}% | `{sample_val}` |")

    lines.append("")
    return "\n".join(lines)


def main() -> None:
    if not os.path.exists(RAW_AWS_PATH) or not os.path.exists(RAW_AZURE_PATH):
        raise FileNotFoundError(
            "Raw billing CSV files not found in data/raw/. Run generate_mock_billing.py first."
        )

    print("Reading raw AWS CUR dataset...")
    aws_df = pd.read_csv(RAW_AWS_PATH)

    print("Reading raw Azure billing dataset...")
    azure_df = pd.read_csv(RAW_AZURE_PATH)

    aws_section = profile_dataframe(
        aws_df,
        dataset_name="1. AWS Cost & Usage Report (`aws_cur_raw.csv`)",
        cost_col="lineItem/UnblendedCost",
        id_col="identity/LineItemId",
    )

    azure_section = profile_dataframe(
        azure_df,
        dataset_name="2. Microsoft Azure Billing (`azure_billing_raw.csv`)",
        cost_col="CostInBillingCurrency",
        id_col=None,
    )

    report_content = "\n".join([
        "# FinOpsFlow Week 1 – Raw Data Profiling Report",
        "",
        "Generated automatically by `src/ingestion/profile_raw_billing.py` prior to missing-value cleaning and Parquet conversion.",
        "",
        aws_section,
        azure_section,
        "## 3. Planned Missing-Value & Anomaly Treatment Rules",
        "1. **Duplicate Removal:** Drop exact duplicate rows (`keep='first'`) so billing expenditure is never double-counted.",
        "2. **Null Monetary Cost Handling:** Drop rows where `UnblendedCost` or `CostInBillingCurrency` is `NaN`, logging exact dropped row counts for financial reconciliation.",
        "3. **Negative Cost Quarantine:** Separate negative cost rows (`< 0`) into an audit/credits log rather than silently corrupting positive usage aggregations.",
        "4. **Non-Critical Categorical Nulls:** Impute missing `product/region` or `MeterCategory` with `'unspecified'` so valid spend rows are preserved.",
        "",
    ])

    os.makedirs(os.path.dirname(REPORT_PATH), exist_ok=True)
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write(report_content)

    print(f"Profiling report successfully written to {REPORT_PATH}")


if __name__ == "__main__":
    main()
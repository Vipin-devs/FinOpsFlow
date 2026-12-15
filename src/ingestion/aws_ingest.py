"""
aws_ingest.py
Week 1 Data Engineering Pipeline:
Reads raw AWS CUR CSV from data/raw/aws_cur_raw.csv, applies documented
missing-value and anomaly treatment rules, reconciles monetary totals,
and writes compressed Parquet output to data/processed/aws_cur_clean.parquet.
"""

import os
import pandas as pd

RAW_AWS_PATH = os.path.join("data", "raw", "aws_cur_raw.csv")
PROCESSED_DIR = os.path.join("data", "processed")
CLEAN_AWS_PARQUET = os.path.join(PROCESSED_DIR, "aws_cur_clean.parquet")
QUARANTINE_AWS_CSV = os.path.join(PROCESSED_DIR, "aws_cur_quarantine_negatives.csv")


def run_aws_ingestion() -> None:
    if not os.path.exists(RAW_AWS_PATH):
        raise FileNotFoundError(f"Missing raw file: {RAW_AWS_PATH}. Run generate_mock_billing.py first.")

    os.makedirs(PROCESSED_DIR, exist_ok=True)

    print("1. Loading raw AWS CUR dataset...")
    df = pd.read_csv(RAW_AWS_PATH)
    raw_row_count = len(df)
    raw_cost_sum = pd.to_numeric(df["lineItem/UnblendedCost"], errors="coerce").sum(skipna=True)
    print(f"   Raw rows loaded: {raw_row_count:,} | Unreconciled cost sum: ${raw_cost_sum:,.2f}")

    # 2. Remove exact duplicate line items
    df_dedup = df.drop_duplicates(subset=["identity/LineItemId"], keep="first").copy()
    duplicates_removed = raw_row_count - len(df_dedup)

    # 3. Enforce numeric data type on cost and usage columns
    df_dedup["lineItem/UnblendedCost"] = pd.to_numeric(df_dedup["lineItem/UnblendedCost"], errors="coerce")
    df_dedup["lineItem/BlendedCost"] = pd.to_numeric(df_dedup["lineItem/BlendedCost"], errors="coerce")
    df_dedup["lineItem/UsageAmount"] = pd.to_numeric(df_dedup["lineItem/UsageAmount"], errors="coerce")

    # 4. Drop rows with null UnblendedCost (cannot fabricate monetary charges)
    null_cost_mask = df_dedup["lineItem/UnblendedCost"].isna()
    null_cost_dropped = int(null_cost_mask.sum())
    df_valid_cost = df_dedup[~null_cost_mask].copy()

    # 5. Quarantine negative cost rows (< 0) for audit instead of corrupting positive spend
    neg_mask = df_valid_cost["lineItem/UnblendedCost"] < 0
    neg_quarantined = int(neg_mask.sum())
    neg_cost_total = float(df_valid_cost.loc[neg_mask, "lineItem/UnblendedCost"].sum())
    df_valid_cost[neg_mask].to_csv(QUARANTINE_AWS_CSV, index=False)

    df_clean = df_valid_cost[~neg_mask].copy()

    # 6. Impute non-critical categorical nulls
    df_clean["product/region"] = df_clean["product/region"].fillna("unspecified")

    # 7. Parse timestamps cleanly
    df_clean["lineItem/UsageStartDate"] = pd.to_datetime(df_clean["lineItem/UsageStartDate"], utc=True)
    df_clean["lineItem/UsageEndDate"] = pd.to_datetime(df_clean["lineItem/UsageEndDate"], utc=True)

    # 8. Write compressed Parquet file using Apache Arrow
    df_clean.to_parquet(CLEAN_AWS_PARQUET, engine="pyarrow", compression="snappy", index=False)

    clean_row_count = len(df_clean)
    clean_cost_sum = float(df_clean["lineItem/UnblendedCost"].sum())
    csv_size_kb = os.path.getsize(RAW_AWS_PATH) / 1024
    parquet_size_kb = os.path.getsize(CLEAN_AWS_PARQUET) / 1024

    print("\n--- AWS CUR INGESTION & RECONCILIATION SUMMARY ---")
    print(f"Duplicates removed         : {duplicates_removed:,}")
    print(f"Null cost rows dropped     : {null_cost_dropped:,}")
    print(f"Negative rows quarantined  : {neg_quarantined:,} (Sum: ${neg_cost_total:,.2f})")
    print(f"Final clean rows           : {clean_row_count:,}")
    print(f"Clean reconciled spend     : ${clean_cost_sum:,.2f}")
    print(f"Storage compression        : {csv_size_kb:,.1f} KB (CSV) -> {parquet_size_kb:,.1f} KB (Parquet)")
    print(f"Saved Parquet output to    : {CLEAN_AWS_PARQUET}")


if __name__ == "__main__":
    run_aws_ingestion()
"""
azure_ingest.py
Week 1 Data Engineering Pipeline (Owned by Mounika):
Reads raw Microsoft Azure billing CSV from data/raw/azure_billing_raw.csv,
removes exact duplicates, drops null cost rows, imputes missing categories,
reconciles monetary totals, and writes compressed Parquet output to
data/processed/azure_billing_clean.parquet.
"""

import os
import pandas as pd

RAW_AZURE_PATH = os.path.join("data", "raw", "azure_billing_raw.csv")
PROCESSED_DIR = os.path.join("data", "processed")
CLEAN_AZURE_PARQUET = os.path.join(PROCESSED_DIR, "azure_billing_clean.parquet")
QUARANTINE_AZURE_CSV = os.path.join(PROCESSED_DIR, "azure_quarantine_negatives.csv")


def run_azure_ingestion() -> None:
    if not os.path.exists(RAW_AZURE_PATH):
        raise FileNotFoundError(
            f"Missing raw file: {RAW_AZURE_PATH}. Run generate_mock_billing.py first."
        )

    os.makedirs(PROCESSED_DIR, exist_ok=True)

    print("1. Loading raw Azure billing dataset...")
    df = pd.read_csv(RAW_AZURE_PATH)
    raw_row_count = len(df)
    raw_cost_sum = pd.to_numeric(df["CostInBillingCurrency"], errors="coerce").sum(skipna=True)
    print(f"   Raw rows loaded: {raw_row_count:,} | Unreconciled cost sum: ${raw_cost_sum:,.2f}")

    # 2. Remove exact duplicate billing records
    df_dedup = df.drop_duplicates(keep="first").copy()
    duplicates_removed = raw_row_count - len(df_dedup)

    # 3. Enforce numeric types on Quantity and CostInBillingCurrency
    df_dedup["Quantity"] = pd.to_numeric(df_dedup["Quantity"], errors="coerce")
    df_dedup["CostInBillingCurrency"] = pd.to_numeric(
        df_dedup["CostInBillingCurrency"], errors="coerce"
    )

    # 4. Drop rows where monetary cost is missing (NaN)
    null_cost_mask = df_dedup["CostInBillingCurrency"].isna()
    null_cost_dropped = int(null_cost_mask.sum())
    df_valid_cost = df_dedup[~null_cost_mask].copy()

    # 5. Quarantine any negative cost anomalies (< 0)
    neg_mask = df_valid_cost["CostInBillingCurrency"] < 0
    neg_quarantined = int(neg_mask.sum())
    neg_cost_total = float(df_valid_cost.loc[neg_mask, "CostInBillingCurrency"].sum())
    if neg_quarantined > 0:
        df_valid_cost[neg_mask].to_csv(QUARANTINE_AZURE_CSV, index=False)

    df_clean = df_valid_cost[~neg_mask].copy()

    # 6. Impute missing categorical fields so valid spend is preserved
    df_clean["MeterCategory"] = df_clean["MeterCategory"].fillna("Unspecified")
    df_clean["ResourceLocation"] = df_clean["ResourceLocation"].fillna("unspecified")

    # 7. Parse Date column cleanly
    df_clean["Date"] = pd.to_datetime(df_clean["Date"], utc=True)

    # 8. Write compressed Parquet output using Apache Arrow
    df_clean.to_parquet(CLEAN_AZURE_PARQUET, engine="pyarrow", compression="snappy", index=False)

    clean_row_count = len(df_clean)
    clean_cost_sum = float(df_clean["CostInBillingCurrency"].sum())
    csv_size_kb = os.path.getsize(RAW_AZURE_PATH) / 1024
    parquet_size_kb = os.path.getsize(CLEAN_AZURE_PARQUET) / 1024

    print("\n--- AZURE BILLING INGESTION & RECONCILIATION SUMMARY ---")
    print(f"Duplicates removed         : {duplicates_removed:,}")
    print(f"Null cost rows dropped     : {null_cost_dropped:,}")
    print(f"Negative rows quarantined  : {neg_quarantined:,} (Sum: ${neg_cost_total:,.2f})")
    print(f"Final clean rows           : {clean_row_count:,}")
    print(f"Clean reconciled spend     : ${clean_cost_sum:,.2f}")
    print(f"Storage compression        : {csv_size_kb:,.1f} KB (CSV) -> {parquet_size_kb:,.1f} KB (Parquet)")
    print(f"Saved Parquet output to    : {CLEAN_AZURE_PARQUET}")


if __name__ == "__main__":
    run_azure_ingestion()

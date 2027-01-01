import os
import pandas as pd

PARQUET_PATH = os.path.join(
    "data", "processed", "azure_billing_clean.parquet"
)


def test_azure_parquet_quality() -> None:
    assert os.path.exists(PARQUET_PATH), "Cleaned Azure Parquet file does not exist."
    df = pd.read_parquet(PARQUET_PATH)
    assert len(df) > 45000, f"Unexpectedly low row count: {len(df)}"
    assert df["CostInBillingCurrency"].isna().sum() == 0, "Null costs found in cleaned data."
    assert (df["CostInBillingCurrency"] < 0).sum() == 0, "Negative costs found in cleaned data."
    assert df["MeterCategory"].isna().sum() == 0, "Unimputed MeterCategory nulls found."
    print(f"All Azure data quality checks passed! Verified {len(df):,} clean rows.")
def test_azure_required_columns():
    df = pd.read_parquet(PARQUET_PATH)

    required_columns = [
        "CostInBillingCurrency",
        "MeterCategory"
    ]

    for column in required_columns:
        assert column in df.columns, f"Missing required column: {column}"
if __name__ == "__main__":
    test_azure_parquet_quality()
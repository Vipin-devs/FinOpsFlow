import os
import pandas as pd

PARQUET_PATH = os.path.join(
    "data",
    "processed",
    "azure_billing_clean.parquet"
)


def profile_azure_data():
    if not os.path.exists(PARQUET_PATH):
        raise FileNotFoundError(
            "Azure cleaned Parquet file not found."
        )

    df = pd.read_parquet(PARQUET_PATH)

    print("\n--- AZURE DATA PROFILING REPORT ---")

    print(f"Total Rows: {len(df)}")
    print(f"Total Columns: {len(df.columns)}")

    print("\nColumn Data Types:")
    print(df.dtypes)

    print("\nMissing Values:")
    print(df.isnull().sum())

    print("\nDuplicate Records:")
    print(df.duplicated().sum())


if __name__ == "__main__":
    profile_azure_data()
"""
generate_mock_billing.py
Generates realistic, synthetic AWS CUR and Azure billing raw CSV files
with intentional data quality issues (nulls, duplicates, invalid values)
for Week 1 Data Profiling & Ingestion testing.
"""

import os
import numpy as np
import pandas as pd

np.random.seed(42)

RAW_DIR = os.path.join("data", "raw")
os.makedirs(RAW_DIR, exist_ok=True)


def generate_aws_cur(num_rows: int = 50000) -> pd.DataFrame:
    """Create synthetic AWS Cost & Usage Report (CUR) records."""
    dates = pd.date_range(start="2026-10-01", end="2026-11-30", freq="h")
    sampled_start = pd.to_datetime(np.random.choice(dates, size=num_rows))
    sampled_end = sampled_start + pd.Timedelta(hours=1)

    services = [
        ("AmazonEC2", "BoxUsage:m5.large", 0.096),
        ("AmazonRDS", "InstanceUsage:db.r5.large", 0.240),
        ("AmazonS3", "TimedStorage-ByteHrs", 0.023),
        ("AWSLambda", "Request-Tier1", 0.0002),
        ("AmazonEKS", "AmazonEKS-Hours:perCluster", 0.100),
    ]
    service_indices = np.random.choice(len(services), size=num_rows, p=[0.40, 0.25, 0.15, 0.10, 0.10])

    product_codes = [services[i][0] for i in service_indices]
    usage_types = [services[i][1] for i in service_indices]
    base_rates = np.array([services[i][2] for i in service_indices])

    quantities = np.round(np.random.uniform(0.5, 24.0, size=num_rows), 4)
    unblended_costs = np.round(quantities * base_rates, 6)
    blended_costs = np.round(unblended_costs * np.random.uniform(0.95, 1.0, size=num_rows), 6)

    accounts = ["111122223333", "444455556666", "777788889999"]
    regions = ["us-east-1", "ap-south-1", "eu-west-1"]

    df = pd.DataFrame({
        "identity/LineItemId": [f"aws-li-{i:07d}" for i in range(num_rows)],
        "lineItem/UsageAccountId": np.random.choice(accounts, size=num_rows, p=[0.5, 0.3, 0.2]),
        "lineItem/UsageStartDate": sampled_start.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "lineItem/UsageEndDate": sampled_end.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "lineItem/ProductCode": product_codes,
        "product/region": np.random.choice(regions, size=num_rows),
        "lineItem/UsageType": usage_types,
        "lineItem/UsageAmount": quantities,
        "lineItem/UnblendedCost": unblended_costs,
        "lineItem/BlendedCost": blended_costs,
        "lineItem/CurrencyCode": "USD",
    })

    # Inject realistic data quality defects
    null_idx = np.random.choice(df.index, size=int(num_rows * 0.015), replace=False)
    df.loc[null_idx, "lineItem/UnblendedCost"] = np.nan

    region_null_idx = np.random.choice(df.index, size=int(num_rows * 0.005), replace=False)
    df.loc[region_null_idx, "product/region"] = np.nan

    neg_idx = np.random.choice(df.index, size=50, replace=False)
    df.loc[neg_idx, "lineItem/UnblendedCost"] = -15.75

    duplicates = df.sample(n=250, random_state=42)
    df = pd.concat([df, duplicates], ignore_index=True)

    return df


def generate_azure_billing(num_rows: int = 50000) -> pd.DataFrame:
    """Create synthetic Microsoft Azure Cost Management export records."""
    dates = pd.date_range(start="2026-10-01", end="2026-11-30", freq="D")
    sampled_dates = np.random.choice(dates, size=num_rows)

    meters = [
        ("Virtual Machines", "D4s v3", "Microsoft.Compute", 0.192),
        ("Azure Database for PostgreSQL", "General Purpose - Compute", "Microsoft.DBforPostgreSQL", 0.280),
        ("Storage", "Hot LRS Data Stored", "Microsoft.Storage", 0.020),
        ("Azure Kubernetes Service", "Standard Tier", "Microsoft.ContainerService", 0.100),
        ("Virtual Network", "Standard Data Transfer", "Microsoft.Network", 0.050),
    ]
    meter_indices = np.random.choice(len(meters), size=num_rows, p=[0.42, 0.23, 0.15, 0.12, 0.08])

    categories = [meters[i][0] for i in meter_indices]
    subcategories = [meters[i][1] for i in meter_indices]
    consumed_services = [meters[i][2] for i in meter_indices]
    base_rates = np.array([meters[i][3] for i in meter_indices])

    quantities = np.round(np.random.uniform(1.0, 48.0, size=num_rows), 4)
    costs = np.round(quantities * base_rates, 6)

    subscriptions = ["sub-prod-001", "sub-analytics-002", "sub-dev-003"]
    locations = ["eastus", "centralindia", "westeurope"]

    df = pd.DataFrame({
        "BillingAccountId": "az-ea-987654",
        "SubscriptionId": np.random.choice(subscriptions, size=num_rows, p=[0.55, 0.30, 0.15]),
        "Date": pd.to_datetime(sampled_dates).strftime("%Y-%m-%d"),
        "MeterCategory": categories,
        "MeterSubCategory": subcategories,
        "ResourceLocation": np.random.choice(locations, size=num_rows),
        "ConsumedService": consumed_services,
        "Quantity": quantities,
        "CostInBillingCurrency": costs,
        "BillingCurrency": "USD",
    })

    # Inject realistic data quality defects
    null_cost_idx = np.random.choice(df.index, size=int(num_rows * 0.012), replace=False)
    df.loc[null_cost_idx, "CostInBillingCurrency"] = np.nan

    null_cat_idx = np.random.choice(df.index, size=int(num_rows * 0.008), replace=False)
    df.loc[null_cat_idx, "MeterCategory"] = np.nan

    duplicates = df.sample(n=200, random_state=42)
    df = pd.concat([df, duplicates], ignore_index=True)

    return df


if __name__ == "__main__":
    print("Generating synthetic AWS CUR raw dataset...")
    aws_df = generate_aws_cur(50000)
    aws_path = os.path.join(RAW_DIR, "aws_cur_raw.csv")
    aws_df.to_csv(aws_path, index=False)
    print(f"Saved {len(aws_df):,} rows to {aws_path}")

    print("Generating synthetic Azure billing raw dataset...")
    azure_df = generate_azure_billing(50000)
    azure_path = os.path.join(RAW_DIR, "azure_billing_raw.csv")
    azure_df.to_csv(azure_path, index=False)
    print(f"Saved {len(azure_df):,} rows to {azure_path}")
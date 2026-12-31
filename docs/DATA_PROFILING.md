# FinOpsFlow Week 1 – Raw Data Profiling Report

Generated automatically by `src/ingestion/profile_raw_billing.py` prior to missing-value cleaning and Parquet conversion.

## 1. AWS Cost & Usage Report (`aws_cur_raw.csv`)
- **Total Raw Rows:** 50,250
- **Total Columns:** 11
- **Exact Duplicate Rows:** 250
- **Duplicate Record IDs:** 250
- **Missing (`NaN`) Cost Rows (`lineItem/UnblendedCost`):** 751 (1.49%)
- **Negative Cost Rows (`< 0`):** 50
- **Zero Cost Rows (`== 0`):** 0
- **Unreconciled Raw Monetary Sum (`lineItem/UnblendedCost`):** $66,784.94

### Column-Level Schema & Null Breakdown
| Column Name | Data Type | Null Count | Null % | Sample Value |
| :--- | :--- | ---: | ---: | :--- |
| `identity/LineItemId` | `str` | 0 | 0.00% | `aws-li-0000000` |
| `lineItem/UsageAccountId` | `int64` | 0 | 0.00% | `111122223333` |
| `lineItem/UsageStartDate` | `str` | 0 | 0.00% | `2026-11-16T22:00:00Z` |
| `lineItem/UsageEndDate` | `str` | 0 | 0.00% | `2026-11-16T23:00:00Z` |
| `lineItem/ProductCode` | `str` | 0 | 0.00% | `AmazonRDS` |
| `product/region` | `str` | 251 | 0.50% | `eu-west-1` |
| `lineItem/UsageType` | `str` | 0 | 0.00% | `InstanceUsage:db.r5.large` |
| `lineItem/UsageAmount` | `float64` | 0 | 0.00% | `21.4169` |
| `lineItem/UnblendedCost` | `float64` | 751 | 1.49% | `5.140056` |
| `lineItem/BlendedCost` | `float64` | 0 | 0.00% | `5.076321` |
| `lineItem/CurrencyCode` | `str` | 0 | 0.00% | `USD` |

## 2. Microsoft Azure Billing (`azure_billing_raw.csv`)
- **Total Raw Rows:** 50,200
- **Total Columns:** 10
- **Exact Duplicate Rows:** 202
- **Duplicate Record IDs:** 202
- **Missing (`NaN`) Cost Rows (`CostInBillingCurrency`):** 600 (1.20%)
- **Negative Cost Rows (`< 0`):** 0
- **Zero Cost Rows (`== 0`):** 0
- **Unreconciled Raw Monetary Sum (`CostInBillingCurrency`):** $198,214.59

### Column-Level Schema & Null Breakdown
| Column Name | Data Type | Null Count | Null % | Sample Value |
| :--- | :--- | ---: | ---: | :--- |
| `BillingAccountId` | `str` | 0 | 0.00% | `az-ea-987654` |
| `SubscriptionId` | `str` | 0 | 0.00% | `sub-prod-001` |
| `Date` | `str` | 0 | 0.00% | `2026-11-24` |
| `MeterCategory` | `str` | 400 | 0.80% | `Azure Kubernetes Service` |
| `MeterSubCategory` | `str` | 0 | 0.00% | `Standard Tier` |
| `ResourceLocation` | `str` | 0 | 0.00% | `eastus` |
| `ConsumedService` | `str` | 0 | 0.00% | `Microsoft.ContainerService` |
| `Quantity` | `float64` | 0 | 0.00% | `46.2161` |
| `CostInBillingCurrency` | `float64` | 600 | 1.20% | `4.62161` |
| `BillingCurrency` | `str` | 0 | 0.00% | `USD` |

## 3. Planned Missing-Value & Anomaly Treatment Rules
1. **Duplicate Removal:** Drop exact duplicate rows (`keep='first'`) so billing expenditure is never double-counted.
2. **Null Monetary Cost Handling:** Drop rows where `UnblendedCost` or `CostInBillingCurrency` is `NaN`, logging exact dropped row counts for financial reconciliation.
3. **Negative Cost Quarantine:** Separate negative cost rows (`< 0`) into an audit/credits log rather than silently corrupting positive usage aggregations.
4. **Non-Critical Categorical Nulls:** Fill missing MeterCategory and ResourceLocation values with "unspecified" to preserve valid spending records.
4. Azure Parquet Data Quality Validation

The cleaned Azure billing dataset was validated successfully.

- Total clean rows: 49,398
- Output format: Parquet
- Missing CostInBillingCurrency values: 0
- Negative cost values: 0
- Missing MeterCategory values: 0

All Azure data quality checks passed successfully.
5. Final Azure Dataset Validation

The cleaned Azure billing dataset was successfully generated and verified.

- Total clean records: 49,398
- Total columns: 10
- Missing values: 0
- Missing CostInBillingCurrency values: 0
- Negative cost values: 0
- Missing MeterCategory values: 0
- Output format: Parquet
- Output file: "data/processed/azure_billing_clean.parquet"

Result: All Azure data quality checks passed successfully. The cleaned dataset is ready for downstream processing.

## 6. Azure Data Quality Validation Methodology

The cleaned Azure billing dataset was validated using Python assertions.

### Validation Checks

1. *File Existence:* Verified that the cleaned Parquet file exists.
2. *Record Count:* Checked that the dataset contains more than 45,000 records.
3. *Missing Cost Values:* Verified that CostInBillingCurrency contains no null values.
4. *Negative Costs:* Checked that no negative billing cost values exist.
5. *Meter Category:* Verified that MeterCategory contains no missing values.

### Validation Outcome

All five validation checks passed successfully.

The validated dataset is ready for downstream FinOpsFlow processing and FOCUS standardization.
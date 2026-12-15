# FinOpsFlow – FOCUS 1.0 Multi-Cloud Schema Mapping Specification

## 1. Purpose
Standardizes heterogeneous raw billing schemas from AWS Cost & Usage Report (CUR) and Microsoft Azure Cost Management into a unified **FinOps Open Cost and Usage Specification (FOCUS 1.0)** analytical table (`fact_focus_billing`) inside DuckDB.

## 2. Cross-Cloud Column Mapping Matrix

| FOCUS 1.0 Standard Column | Data Type | AWS CUR Source Column | Azure Billing Source Column | Normalization Rule |
| :--- | :--- | :--- | :--- | :--- |
| `ChargeId` | `VARCHAR` | `identity/LineItemId` | Generated MD5/Row Hash (`az-li-...`) | Unique deterministic line-item identifier |
| `ProviderName` | `VARCHAR` | Static `'AWS'` | Static `'Azure'` | Cloud vendor identifier |
| `BillingAccountId` | `VARCHAR` | `lineItem/UsageAccountId` | `SubscriptionId` | Sub-account / subscription boundary |
| `ChargePeriodStart` | `TIMESTAMP` | `lineItem/UsageStartDate` | `Date` | Standardized UTC timestamp |
| `ChargePeriodEnd` | `TIMESTAMP` | `lineItem/UsageEndDate` | `Date + INTERVAL 1 DAY` | Standardized UTC end boundary |
| `ServiceName` | `VARCHAR` | `lineItem/ProductCode` | `MeterCategory` | Raw vendor service label |
| `ServiceCategory` | `VARCHAR` | Mapped via dictionary | Mapped via dictionary | Unified FinOps category (`Compute`, `Database`, `Storage`, `Containers`, `Networking`, `Serverless`) |
| `ResourceType` | `VARCHAR` | `lineItem/UsageType` | `MeterSubCategory` | SKU / instance family descriptor |
| `RegionName` | `VARCHAR` | `product/region` | `ResourceLocation` | Normalized lowercase region slug |
| `ConsumedQuantity` | `DOUBLE` | `lineItem/UsageAmount` | `Quantity` | Numeric usage volume |
| `BilledCost` | `DOUBLE` | `lineItem/UnblendedCost` | `CostInBillingCurrency` | Invoice-level unblended monetary charge |
| `EffectiveCost` | `DOUBLE` | `lineItem/BlendedCost` | `CostInBillingCurrency` | Amortized/effective cost after discounts |
| `BillingCurrency` | `VARCHAR` | `lineItem/CurrencyCode` | `BillingCurrency` | ISO 4217 currency code (`USD`) |

## 3. Compute Service Normalization Audit (AWS EC2 vs. Azure VMs)
- **AWS `AmazonEC2` (`BoxUsage:m5.large`)** and **Azure `Virtual Machines` (`D4s v3`)** are both mapped to `ServiceCategory = 'Compute'`.
- Monetary reconciliation check verifies that `SUM(BilledCost)` in `fact_focus_billing` equals `SUM(raw_aws_cur.UnblendedCost) + SUM(raw_azure_billing.CostInBillingCurrency)` with zero variance.
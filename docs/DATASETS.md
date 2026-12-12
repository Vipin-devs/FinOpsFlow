# FinOpsFlow Dataset Registry & Governance

## 1. Dataset Sourcing Policy
Per Infotact Solutions internship guidelines, realistic mock cloud billing datasets are used during initial development and validation prior to production-stage official dataset handoff. All raw files are preserved unmodified inside `data/raw/`.

## 2. Dataset Inventory

### A. AWS Cost & Usage Report (CUR) Mock Dataset
- **Local Path:** `data/raw/aws_cur_raw.csv`
- **Schema Reference:** AWS Cost and Usage Report (CUR) Data Dictionary (Official AWS Documentation)
- **License / Attribution:** Synthetic mock data generated strictly following public AWS CUR column conventions (`lineItem/*`, `product/*`). Clearly labeled as synthetic for educational/internship development.
- **Key Columns:** `identity/LineItemId`, `lineItem/UsageAccountId`, `lineItem/UsageStartDate`, `lineItem/UsageEndDate`, `lineItem/ProductCode`, `product/region`, `lineItem/UsageType`, `lineItem/UnblendedCost`, `lineItem/BlendedCost`, `lineItem/CurrencyCode`.
- **Intentional Data Quality Defects Included:** Missing `UnblendedCost` nulls (~1.5%), duplicate `LineItemId` records (250 rows), negative/corrupt cost anomalies (50 rows), and missing region values (~0.5%).

### B. Microsoft Azure Cost Details Mock Dataset
- **Local Path:** `data/raw/azure_billing_raw.csv`
- **Schema Reference:** Microsoft Azure Enterprise Agreement (EA) / MCA Cost Management Export Schema
- **License / Attribution:** Synthetic mock data generated strictly following public Azure Cost Management column conventions. Clearly labeled as synthetic.
- **Key Columns:** `BillingAccountId`, `SubscriptionId`, `Date`, `MeterCategory`, `MeterSubCategory`, `ResourceLocation`, `ConsumedService`, `Quantity`, `CostInBillingCurrency`, `BillingCurrency`.
- **Intentional Data Quality Defects Included:** Null `CostInBillingCurrency` entries (~1.2%), missing `MeterCategory` values (~0.8%), and duplicate rows (200 rows).
# FinOpsFlow FOCUS 1.0 Mapping Reference

| Target FOCUS 1.0 Column | AWS CUR Source | Azure Billing Source | Notes / Validation Rule |
| :--- | :--- | :--- | :--- |
| `EffectiveCost` | `lineItem/UnblendedCost` | `CostInBillingCurrency` | Numeric, non-null after cleaning; verify currency alignment |
| `ServiceCategory` | `product/productFamily` | `MeterCategory` | Standardize compute/VM labels (e.g., EC2 vs. Virtual Machines) |
| `SkuId` | `lineItem/UsageType` | `MeterId` | Preserve vendor SKU ID for auditability |
| `UsageQuantity` | `lineItem/UsageAmount` | `Quantity` | Cast to float; flag negative/credit rows separately |

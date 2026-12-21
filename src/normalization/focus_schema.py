"""Starter FOCUS 1.0 schema mapping and validation helpers for FinOpsFlow."""

FOCUS_1_0_COLUMNS = [
    "BillingPeriodStart",
    "BillingPeriodEnd",
    "ProviderName",
    "ServiceCategory",
    "SkuId",
    "EffectiveCost",
    "BillingCurrency",
]

AWS_TO_FOCUS_MAP = {
    "lineItem/UnblendedCost": "EffectiveCost",
    "product/productFamily": "ServiceCategory",
    "lineItem/UsageType": "SkuId",
    "lineItem/UsageAmount": "UsageQuantity",
}

AZURE_TO_FOCUS_MAP = {
    "CostInBillingCurrency": "EffectiveCost",
    "MeterCategory": "ServiceCategory",
    "MeterId": "SkuId",
    "Quantity": "UsageQuantity",
}

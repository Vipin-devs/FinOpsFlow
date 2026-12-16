SELECT
    ChargeId AS charge_id,
    ProviderName AS provider_name,
    BillingAccountId AS billing_account_id,
    CAST(ChargePeriodStart AS DATE) AS charge_date,
    ChargePeriodStart AS charge_period_start,
    ChargePeriodEnd AS charge_period_end,
    ServiceName AS service_name,
    ServiceCategory AS service_category,
    ResourceType AS resource_type,
    RegionName AS region_name,
    ConsumedQuantity AS consumed_quantity,
    BilledCost AS billed_cost,
    EffectiveCost AS effective_cost,
    BillingCurrency AS billing_currency
FROM main.fact_focus_billing
WHERE BilledCost >= 0
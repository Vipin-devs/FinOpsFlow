SELECT
    charge_date,
    provider_name,
    billing_account_id,
    service_category,
    service_name,
    COUNT(charge_id) AS total_line_items,
    ROUND(SUM(consumed_quantity), 4) AS total_usage_quantity,
    ROUND(SUM(billed_cost), 2) AS total_billed_cost_usd,
    ROUND(SUM(effective_cost), 2) AS total_effective_cost_usd
FROM {{ ref('stg_focus_billing') }}
GROUP BY 1, 2, 3, 4, 5
ORDER BY charge_date DESC, total_billed_cost_usd DESC
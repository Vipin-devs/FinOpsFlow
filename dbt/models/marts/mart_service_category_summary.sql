WITH category_totals AS (
    SELECT
        provider_name,
        service_category,
        COUNT(charge_id) AS total_records,
        ROUND(SUM(consumed_quantity), 2) AS total_usage_qty,
        ROUND(SUM(billed_cost), 2) AS total_billed_usd,
        ROUND(SUM(effective_cost), 2) AS total_effective_usd
    FROM {{ ref('stg_focus_billing') }}
    GROUP BY 1, 2
),
grand_total AS (
    SELECT SUM(total_billed_usd) AS overall_spend_usd
    FROM category_totals
)
SELECT
    c.provider_name,
    c.service_category,
    c.total_records,
    c.total_usage_qty,
    c.total_billed_usd,
    c.total_effective_usd,
    ROUND((c.total_billed_usd / NULLIF(c.total_usage_qty, 0)), 4) AS avg_unit_cost_usd,
    ROUND((c.total_billed_usd / g.overall_spend_usd) * 100, 2) AS spend_share_pct
FROM category_totals c
CROSS JOIN grand_total g
ORDER BY c.total_billed_usd DESC
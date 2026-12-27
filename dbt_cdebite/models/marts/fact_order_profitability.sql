{{ config(materialized='table') }}

SELECT
    o.order_id,
    o.user_id AS customer_id,
    o.restaurant_id,
    o.courier_id,
    TO_DATE(o.placed_at) AS order_date,

    o.order_status,
    o.subtotal_amount,
    o.delivery_fee,
    o.discount_amount,
    o.total_amount,

    c.commission_pct,

    ROUND(
        o.subtotal_amount * c.commission_pct / 100,
        2
    ) AS restaurant_commission_revenue,

    o.approved_refund_amount,

    cc.allocated_base_cost_per_order,
    cc.peak_bonus_per_order,
    cc.estimated_courier_cost_per_order,

    ROUND(
        (o.subtotal_amount * c.commission_pct / 100)
        + o.delivery_fee
        - o.discount_amount
        - o.approved_refund_amount
        - COALESCE(cc.estimated_courier_cost_per_order, 0),
        2
    ) AS estimated_contribution_margin

FROM {{ ref('int_orders_enriched') }} o

LEFT JOIN {{ ref('stg_restaurant_commission_contracts') }} c
    ON o.restaurant_id = c.restaurant_id
    AND TO_DATE(o.placed_at)
        BETWEEN c.effective_from AND c.effective_to

LEFT JOIN {{ ref('int_courier_daily_costs') }} cc
    ON o.courier_id = cc.courier_id
    AND TO_DATE(o.placed_at) = cc.shift_date
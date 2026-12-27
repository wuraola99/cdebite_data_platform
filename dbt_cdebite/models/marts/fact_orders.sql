
{{ config(materialized='table') }}

SELECT
    -- Grain: one row per order
    o.order_id,

    -- Dimension keys
    o.user_id AS customer_id,
    o.restaurant_id,
    o.courier_id,
    d.date_day AS order_date,
    pr.campaign_promo_id,

    -- Order details
    o.order_status,
    o.promo_code,
    o.placed_at,
    o.delivered_at,

    -- Order financial measures
    o.subtotal_amount,
    o.delivery_fee,
    o.discount_amount,
    o.total_amount,

    -- Order item measures
    o.total_items,
    o.total_quantity,
    o.items_subtotal,

    -- Payment measures
    o.total_payment_attempts,
    o.successful_payment_attempts,
    o.failed_payment_attempts,
    o.successful_payment_amount,
    o.failed_payment_amount,
    o.latest_payment_status,

    -- Refund and support measures
    o.total_support_tickets,
    o.approved_refund_amount,
    o.pending_refund_amount,
    o.approved_tickets,
    o.pending_tickets,

    -- Delivery duration in minutes
    CASE
        WHEN o.delivered_at IS NOT NULL
        THEN ROUND(
            (UNIX_TIMESTAMP(o.delivered_at) -
             UNIX_TIMESTAMP(o.placed_at)) / 60,
            2
        )
        ELSE NULL
    END AS total_delivery_minutes,

    -- Useful analytical flags
    CASE
        WHEN LOWER(o.order_status) = 'delivered' THEN TRUE
        ELSE FALSE
    END AS is_delivered,

    CASE
        WHEN LOWER(o.order_status) = 'cancelled' THEN TRUE
        ELSE FALSE
    END AS is_cancelled

FROM {{ ref('int_orders_enriched') }} o

LEFT JOIN {{ ref('dim_customers') }} c
    ON o.user_id = c.customer_id

LEFT JOIN {{ ref('dim_restaurants') }} r
    ON o.restaurant_id = r.restaurant_id

LEFT JOIN {{ ref('dim_couriers') }} co
    ON o.courier_id = co.courier_id

LEFT JOIN {{ ref('dim_promotions') }} pr
   ON LOWER(TRIM(o.promo_code)) = LOWER(TRIM(pr.promo_code))

LEFT JOIN {{ ref('dim_date') }} d
    ON TO_DATE(o.placed_at) = d.date_day

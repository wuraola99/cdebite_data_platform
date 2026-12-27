{{ config(materialized='table') }}

SELECT
    -- Grain: one row per order item
    oi.order_item_id,
    oi.order_id,

    -- Order context
    o.user_id AS customer_id,
    o.restaurant_id,
    o.courier_id,
    o.order_status,
    o.promo_code,
    CAST(o.placed_at AS DATE) AS order_date,

    -- Item details
    oi.item_name,
    oi.item_category,

    -- Measures
    oi.quantity,
    oi.unit_price,
    oi.line_total,

    -- Timestamps
    oi.created_at AS item_created_at

FROM {{ ref('stg_order_items') }} oi

LEFT JOIN {{ ref('stg_orders') }} o
    ON oi.order_id = o.order_id
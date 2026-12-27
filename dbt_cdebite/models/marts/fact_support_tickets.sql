{{ config(materialized='table') }}

SELECT
    s.ticket_id,
    s.order_id,
    s.reason,
    s.refund_amount,
    s.status,
    s.created_at,

    CASE
        WHEN o.order_id IS NOT NULL THEN TRUE
        ELSE FALSE
    END AS is_order_matched,

    o.user_id AS customer_id,
    o.restaurant_id,
    o.courier_id,
    o.order_status

FROM {{ ref('stg_support_refunds_disputes') }} s

LEFT JOIN {{ ref('stg_orders') }} o
    ON s.order_id = o.order_id
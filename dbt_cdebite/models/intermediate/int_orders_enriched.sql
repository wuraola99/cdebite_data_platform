
{{ config(materialized='view') }}

SELECT
    o.order_id,
    o.user_id,
    o.restaurant_id,
    o.courier_id,
    o.order_status,
    o.promo_code,

    o.subtotal_amount,
    o.delivery_fee,
    o.discount_amount,
    o.total_amount,

    o.placed_at,
    o.delivered_at,

    COALESCE(i.total_items, 0) AS total_items,
    COALESCE(i.total_quantity, 0) AS total_quantity,
    COALESCE(i.items_subtotal, 0) AS items_subtotal,

    COALESCE(p.total_payment_attempts, 0) AS total_payment_attempts,
    COALESCE(p.successful_payment_attempts, 0) AS successful_payment_attempts,
    COALESCE(p.failed_payment_attempts, 0) AS failed_payment_attempts,
    COALESCE(p.successful_payment_amount, 0) AS successful_payment_amount,
    COALESCE(p.failed_payment_amount, 0) AS failed_payment_amount,
    p.latest_payment_status,

    COALESCE(s.total_support_tickets, 0) AS total_support_tickets,
    COALESCE(s.approved_refund_amount, 0) AS approved_refund_amount,
    COALESCE(s.pending_refund_amount, 0) AS pending_refund_amount,
    COALESCE(s.approved_tickets, 0) AS approved_tickets,
    COALESCE(s.pending_tickets, 0) AS pending_tickets

FROM {{ ref('stg_orders') }} o

LEFT JOIN {{ ref('int_order_items_aggregated') }} i
    ON o.order_id = i.order_id

LEFT JOIN {{ ref('int_payments_by_order') }} p
    ON o.order_id = p.order_id

LEFT JOIN {{ ref('int_support_by_order') }} s
    ON o.order_id = s.order_id

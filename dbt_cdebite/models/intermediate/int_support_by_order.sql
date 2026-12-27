
{{ config(materialized='view') }}

SELECT
    order_id,

    COUNT(DISTINCT ticket_id) AS total_support_tickets,

    SUM(CASE
        WHEN LOWER(status) = 'approved' THEN refund_amount
        ELSE 0
    END) AS approved_refund_amount,

    SUM(CASE
        WHEN LOWER(status) = 'pending' THEN refund_amount
        ELSE 0
    END) AS pending_refund_amount,

    SUM(CASE
        WHEN LOWER(status) = 'approved' THEN 1
        ELSE 0
    END) AS approved_tickets,

    SUM(CASE
        WHEN LOWER(status) = 'pending' THEN 1
        ELSE 0
    END) AS pending_tickets

FROM {{ ref('stg_support_refunds_disputes') }}
GROUP BY order_id

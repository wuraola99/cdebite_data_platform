
{{ config(materialized='view') }}

WITH payment_summary AS (
    SELECT
        order_id,
        COUNT(DISTINCT payment_id) AS total_payment_attempts,

        SUM(CASE
            WHEN LOWER(payment_status) = 'succeeded' THEN 1
            ELSE 0
        END) AS successful_payment_attempts,

        SUM(CASE
            WHEN LOWER(payment_status) = 'failed' THEN 1
            ELSE 0
        END) AS failed_payment_attempts,

        SUM(CASE
            WHEN LOWER(payment_status) = 'succeeded' THEN amount
            ELSE 0
        END) AS successful_payment_amount,

        SUM(CASE
            WHEN LOWER(payment_status) = 'failed' THEN amount
            ELSE 0
        END) AS failed_payment_amount,

        MAX(attempt_number) AS max_attempt_number

    FROM {{ ref('stg_payments') }}
    GROUP BY order_id
),

latest_payment AS (
    SELECT
        order_id,
        LOWER(payment_status) AS latest_payment_status
    FROM {{ ref('stg_payments') }}
    QUALIFY ROW_NUMBER() OVER (
        PARTITION BY order_id
        ORDER BY attempt_number DESC, updated_at DESC
    ) = 1
)

SELECT
    p.*,
    l.latest_payment_status
FROM payment_summary p
LEFT JOIN latest_payment l
    ON p.order_id = l.order_id

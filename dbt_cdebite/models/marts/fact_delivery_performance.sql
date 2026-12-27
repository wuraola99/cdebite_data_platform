{{ config(materialized='table') }}

SELECT
    order_id,
    user_id AS customer_id,
    restaurant_id,
    courier_id,
    TO_DATE(placed_at) AS order_date,
    order_status,

    placed_at,
    preparing_at,
    picked_up_at,
    delivered_at,
    cancelled_at,

    CASE
        WHEN preparing_at IS NOT NULL
        THEN ROUND(
            (UNIX_TIMESTAMP(preparing_at) -
             UNIX_TIMESTAMP(placed_at)) / 60, 2
        )
    END AS restaurant_prep_minutes,

    CASE
        WHEN picked_up_at IS NOT NULL AND preparing_at IS NOT NULL
        THEN ROUND(
            (UNIX_TIMESTAMP(picked_up_at) -
             UNIX_TIMESTAMP(preparing_at)) / 60, 2
        )
    END AS courier_wait_minutes,

    CASE
        WHEN delivered_at IS NOT NULL AND picked_up_at IS NOT NULL
        THEN ROUND(
            (UNIX_TIMESTAMP(delivered_at) -
             UNIX_TIMESTAMP(picked_up_at)) / 60, 2
        )
    END AS courier_transit_minutes,

    CASE
        WHEN delivered_at IS NOT NULL
        THEN ROUND(
            (UNIX_TIMESTAMP(delivered_at) -
             UNIX_TIMESTAMP(placed_at)) / 60, 2
        )
    END AS total_delivery_minutes,

    CASE WHEN LOWER(order_status) = 'delivered'
         THEN TRUE ELSE FALSE END AS is_delivered,

    CASE WHEN LOWER(order_status) = 'cancelled'
         THEN TRUE ELSE FALSE END AS is_cancelled

FROM {{ ref('stg_orders') }}
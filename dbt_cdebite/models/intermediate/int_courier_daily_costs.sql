{{ config(materialized='view') }}

WITH daily_shifts AS (
    SELECT
        courier_id,
        TO_DATE(shift_start_ts) AS shift_date,
        SUM(
            (UNIX_TIMESTAMP(shift_end_ts) -
             UNIX_TIMESTAMP(shift_start_ts)) / 3600
            * base_hourly_rate
        ) AS daily_base_cost,
        MAX(peak_bonus_per_order) AS peak_bonus_per_order
    FROM {{ ref('stg_courier_shifts_incentives') }}
    GROUP BY
        courier_id,
        TO_DATE(shift_start_ts)
),

daily_orders AS (
    SELECT
        courier_id,
        TO_DATE(placed_at) AS order_date,
        COUNT(*) AS orders_per_day
    FROM {{ ref('stg_orders') }}
    WHERE courier_id IS NOT NULL
    GROUP BY
        courier_id,
        TO_DATE(placed_at)
)

SELECT
    s.courier_id,
    s.shift_date,
    s.daily_base_cost,
    s.peak_bonus_per_order,
    o.orders_per_day,
    ROUND(
        s.daily_base_cost / NULLIF(o.orders_per_day, 0),
        2
    ) AS allocated_base_cost_per_order,
    ROUND(
        s.daily_base_cost / NULLIF(o.orders_per_day, 0)
        + s.peak_bonus_per_order,
        2
    ) AS estimated_courier_cost_per_order
FROM daily_shifts s
INNER JOIN daily_orders o
    ON s.courier_id = o.courier_id
    AND s.shift_date = o.order_date
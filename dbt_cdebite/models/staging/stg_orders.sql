
{{ config(materialized='view') }}

SELECT
    CAST(order_id AS STRING) AS order_id,
    CAST(user_id AS STRING) AS user_id,
    CAST(restaurant_id AS STRING) AS restaurant_id,
    CAST(courier_id AS STRING) AS courier_id,
    TRIM(order_status) AS order_status,
    TRIM(promo_code) AS promo_code,
    subtotal_amount,
    delivery_fee,
    discount_amount,
    total_amount,
    placed_at,
    preparing_at,
    picked_up_at,
    delivered_at,
    cancelled_at,
    updated_at
FROM read_files(
    '/Volumes/cdebite/raw/raw_files/databricks_compatible/postgres/orders.parquet',
    format => 'parquet'
)

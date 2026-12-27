{{ config(materialized='table') }}

SELECT
    event_id,
    session_id,
    user_id AS customer_id,
    order_id,
    restaurant_id,
    event_name,
    event_timestamp,
    TO_DATE(event_timestamp) AS event_date,
    promo_code,
    device_platform,
    app_version,
    city,
    event_properties
FROM {{ ref('stg_app_events') }}
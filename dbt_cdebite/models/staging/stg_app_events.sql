
{{ config(materialized='view') }}

SELECT
    TRIM(event_id) AS event_id,
    TRIM(session_id) AS session_id,
    NULLIF(TRIM(user_id), '') AS user_id,
    NULLIF(TRIM(order_id), '') AS order_id,
    NULLIF(TRIM(restaurant_id), '') AS restaurant_id,
    LOWER(TRIM(event_name)) AS event_name,
    event_timestamp,
    ingested_at,
    UPPER(TRIM(promo_code)) AS promo_code,
    LOWER(TRIM(device_platform)) AS device_platform,
    TRIM(app_version) AS app_version,
    INITCAP(TRIM(city)) AS city,
    event_properties
FROM read_files(
    '/Volumes/cdebite/raw/raw_files/databricks_compatible/s3/app_events',
    format => 'parquet'
)


{{ config(materialized='view') }}

SELECT
    TRIM(ping_id) AS ping_id,
    TRIM(courier_id) AS courier_id,
    NULLIF(TRIM(order_id), '') AS order_id,
    ping_timestamp,
    received_at,
    latitude,
    longitude,
    speed_kmh,
    heading_deg,
    accuracy_m,
    LOWER(TRIM(courier_status)) AS courier_status,
    battery_pct
FROM read_files(
    '/Volumes/cdebite/raw/raw_files/databricks_compatible/s3/driver_gps_pings',
    format => 'parquet'
)

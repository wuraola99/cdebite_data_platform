
{{ config(materialized='view') }}

SELECT
    TRIM(shift_id) AS shift_id,
    TRIM(courier_id) AS courier_id,
    INITCAP(TRIM(city)) AS city,
    LOWER(TRIM(vehicle_type)) AS vehicle_type,
    TRY_CAST(shift_start_ts AS TIMESTAMP) AS shift_start_ts,
    TRY_CAST(shift_end_ts AS TIMESTAMP) AS shift_end_ts,
    TRY_CAST(base_hourly_rate AS DECIMAL(10, 2)) AS base_hourly_rate,
    TRY_CAST(peak_bonus_per_order AS DECIMAL(10, 2)) AS peak_bonus_per_order
FROM read_files(
    '/Volumes/cdebite/raw/raw_files/databricks_compatible/google_sheets/courier_shifts_incentives.parquet',
    format => 'parquet'
)

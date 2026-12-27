
{{ config(materialized='view') }}

SELECT
    CAST(courier_id AS STRING) AS courier_id,
    TRIM(full_name) AS full_name,
    NULLIF(TRIM(phone_number), '') AS phone_number,
    INITCAP(TRIM(city)) AS city,
    LOWER(TRIM(vehicle_type)) AS vehicle_type,
    created_at
FROM read_files(
    '/Volumes/cdebite/raw/raw_files/databricks_compatible/postgres/couriers.parquet',
    format => 'parquet'
)

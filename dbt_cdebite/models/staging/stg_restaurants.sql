
{{ config(materialized='view') }}

SELECT
    CAST(restaurant_id AS STRING) AS restaurant_id,
    TRIM(restaurant_name) AS restaurant_name,
    INITCAP(TRIM(cuisine_type)) AS cuisine_type,
    INITCAP(TRIM(city)) AS city,
    TRIM(street_address) AS street_address,
    latitude,
    longitude,
    avg_prep_time_mins,
    is_active,
    created_at,
    updated_at
FROM read_files(
    '/Volumes/cdebite/raw/raw_files/databricks_compatible/postgres/restaurants.parquet',
    format => 'parquet'
)

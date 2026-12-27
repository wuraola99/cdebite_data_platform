
{{ config(materialized='table') }}

SELECT
    courier_id,
    full_name,
    city,
    vehicle_type,
    created_at
FROM {{ ref('stg_couriers') }}

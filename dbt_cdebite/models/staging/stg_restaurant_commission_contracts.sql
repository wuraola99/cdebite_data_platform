
{{ config(materialized='view') }}

SELECT
    TRIM(contract_id) AS contract_id,
    TRIM(restaurant_id) AS restaurant_id,
    TRIM(restaurant_name) AS restaurant_name,
    TRY_CAST(commission_pct AS DECIMAL(5, 2)) AS commission_pct,
    TRY_CAST(onboarding_fee AS DECIMAL(10, 2)) AS onboarding_fee,
    TRY_CAST(effective_from AS DATE) AS effective_from,
    TRY_CAST(effective_to AS DATE) AS effective_to
FROM read_files(
    '/Volumes/cdebite/raw/raw_files/databricks_compatible/google_sheets/restaurant_commission_contracts.parquet',
    format => 'parquet'
)

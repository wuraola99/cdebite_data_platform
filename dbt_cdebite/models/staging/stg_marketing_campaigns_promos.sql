
{{ config(materialized='view') }}

SELECT
    TRIM(campaign_promo_id) AS campaign_promo_id,
    TRIM(campaign_name) AS campaign_name,
    UPPER(TRIM(promo_code)) AS promo_code,
    LOWER(TRIM(discount_type)) AS discount_type,
    TRY_CAST(discount_value AS DECIMAL(10, 2)) AS discount_value,
    TRY_CAST(min_order_subtotal AS DECIMAL(10, 2)) AS min_order_subtotal,
    TRY_CAST(start_date AS DATE) AS start_date,
    TRY_CAST(end_date AS DATE) AS end_date,
    INITCAP(TRIM(target_city)) AS target_city
FROM read_files(
    '/Volumes/cdebite/raw/raw_files/databricks_compatible/google_sheets/marketing_campaigns_promos.parquet',
    format => 'parquet'
)


{{ config(materialized='view') }}

SELECT
    CAST(order_item_id AS STRING) AS order_item_id,
    CAST(order_id AS STRING) AS order_id,
    TRIM(item_name) AS item_name,
    TRIM(item_category) AS item_category,
    quantity,
    unit_price,
    line_total,
    created_at
FROM read_files(
    '/Volumes/cdebite/raw/raw_files/databricks_compatible/postgres/order_items.parquet',
    format => 'parquet'
)


{{ config(materialized='view') }}

SELECT
    TRIM(ticket_id) AS ticket_id,
    TRIM(order_id) AS order_id,
    INITCAP(TRIM(reason)) AS reason,
    TRY_CAST(refund_amount AS DECIMAL(10, 2)) AS refund_amount,
    LOWER(TRIM(status)) AS status,
    TRY_CAST(created_at AS TIMESTAMP) AS created_at
FROM read_files(
    '/Volumes/cdebite/raw/raw_files/databricks_compatible/google_sheets/support_refunds_disputes.parquet',
    format => 'parquet'
)

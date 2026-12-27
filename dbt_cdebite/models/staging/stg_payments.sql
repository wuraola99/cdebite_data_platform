
{{ config(materialized='view') }}

SELECT
    CAST(payment_id AS STRING) AS payment_id,
    CAST(order_id AS STRING) AS order_id,
    TRIM(payment_method) AS payment_method,
    TRIM(payment_status) AS payment_status,
    amount,
    UPPER(TRIM(currency)) AS currency,
    TRIM(provider_txn_ref) AS provider_txn_ref,
    attempt_number,
    created_at,
    updated_at
FROM read_files(
    '/Volumes/cdebite/raw/raw_files/databricks_compatible/postgres/payments.parquet',
    format => 'parquet'
)

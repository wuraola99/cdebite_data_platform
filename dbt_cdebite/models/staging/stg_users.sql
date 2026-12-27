
{{ config(materialized='view') }}

SELECT
    CAST(user_id AS STRING) AS user_id,
    TRIM(full_name) AS full_name,
    LOWER(TRIM(email)) AS email,
    NULLIF(TRIM(phone_number), '') AS phone_number,
    INITCAP(TRIM(city)) AS city,
    signup_at,
    TRIM(account_status) AS account_status,
    updated_at
FROM read_files(
    '/Volumes/cdebite/raw/raw_files/databricks_compatible/postgres/users.parquet',
    format => 'parquet'
)

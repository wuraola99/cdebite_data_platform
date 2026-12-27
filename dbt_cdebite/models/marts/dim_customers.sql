
{{ config(materialized='table') }}

SELECT
    user_id AS customer_id,
    full_name,
    email,
    phone_number,
    city,
    signup_at,
    account_status
FROM {{ ref('stg_users') }}

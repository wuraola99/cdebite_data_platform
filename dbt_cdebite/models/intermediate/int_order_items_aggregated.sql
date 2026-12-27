
{{ config(materialized='view') }}

SELECT
    order_id,
    COUNT(DISTINCT order_item_id) AS total_items,
    SUM(quantity) AS total_quantity,
    SUM(line_total) AS items_subtotal,
    AVG(unit_price) AS average_unit_price
FROM {{ ref('stg_order_items') }}
GROUP BY order_id

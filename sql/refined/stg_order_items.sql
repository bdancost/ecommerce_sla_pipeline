DROP TABLE IF EXISTS refined_order_items;

CREATE TABLE refined_order_items AS
WITH dedup AS (
    SELECT
        *,
        ROW_NUMBER() OVER (PARTITION BY order_item_id ORDER BY order_id ASC) AS rn
    FROM raw_order_items
)
SELECT
    TRIM(order_item_id) AS order_item_id,
    TRIM(order_id) AS order_id,
    TRIM(product_id) AS product_id,
    CAST(quantity AS INTEGER) AS quantity,
    CAST(unit_price_at_purchase AS REAL) AS unit_price_at_purchase,
    CAST(discount_amount AS REAL) AS discount_amount,
    LOWER(TRIM(item_status)) AS item_status,
    CAST(sla_prep_hours AS INTEGER) AS sla_prep_hours,
    ROUND(
        (CAST(quantity AS INTEGER) * CAST(unit_price_at_purchase AS REAL))
        - CAST(discount_amount AS REAL),
        2
    ) AS net_item_value
FROM dedup
WHERE rn = 1;
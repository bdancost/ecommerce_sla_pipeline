DROP TABLE IF EXISTS refined_orders;

CREATE TABLE refined_orders AS
WITH dedup AS (
    SELECT
        *,
        ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY order_purchase_at DESC) AS rn
    FROM raw_orders
),
cleaned AS (
    SELECT
        TRIM(order_id) AS order_id,
        TRIM(customer_id) AS customer_id,
        LOWER(TRIM(order_status)) AS order_status,
        NULLIF(TRIM(order_purchase_at), '') AS order_purchase_at,
        NULLIF(TRIM(order_approved_at), '') AS order_approved_at,
        NULLIF(TRIM(order_shipped_at), '') AS order_shipped_at,
        NULLIF(TRIM(order_estimated_delivery_date), '') AS estimated_delivery_date,
        NULLIF(TRIM(order_delivered_at), '') AS delivered_at,
        TRIM(carrier) AS carrier,
        CAST(freight_value AS REAL) AS freight_value
    FROM dedup
    WHERE rn = 1
)
SELECT
    *,
    CASE
        WHEN order_status = 'delivered'
             AND delivered_at IS NOT NULL
             AND DATE(delivered_at) > DATE(estimated_delivery_date)
        THEN 1
        ELSE 0
    END AS is_delayed,
    CASE
        WHEN order_status = 'delivered' AND delivered_at IS NOT NULL
        THEN CAST(julianday(DATE(delivered_at)) - julianday(DATE(estimated_delivery_date)) AS INTEGER)
        ELSE NULL
    END AS delay_days
FROM cleaned;

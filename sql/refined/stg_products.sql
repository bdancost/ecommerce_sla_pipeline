DROP TABLE IF EXISTS refined_products;

CREATE TABLE refined_products AS
WITH dedup AS (
    SELECT
        *,
        ROW_NUMBER() OVER (PARTITION BY product_id ORDER BY sku ASC) AS rn
    FROM raw_products
)
SELECT
    TRIM(product_id) AS product_id,
    UPPER(TRIM(sku)) AS sku,
    TRIM(product_name) AS product_name,
    TRIM(category) AS category,
    CAST(unit_price AS REAL) AS unit_price,
    CAST(stock_qty AS INTEGER) AS stock_qty
FROM dedup
WHERE rn = 1;
DROP TABLE IF EXISTS refined_customers;

CREATE TABLE refined_customers AS
WITH dedup AS (
    SELECT
        *,
        ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY created_at DESC) AS rn
    FROM raw_customers
)
SELECT
    TRIM(customer_id) AS customer_id,
    TRIM(name) AS name,
    LOWER(TRIM(email)) AS email,
    UPPER(TRIM(state)) AS state,
    TRIM(city) AS city,
    TRIM(created_at) AS created_at
FROM dedup
WHERE rn = 1;
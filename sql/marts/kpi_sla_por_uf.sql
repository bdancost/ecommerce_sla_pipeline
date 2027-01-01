DROP TABLE IF EXISTS mart_kpi_sla_por_uf;

CREATE TABLE mart_kpi_sla_por_uf AS
SELECT
    c.state AS uf,
    COUNT(*) AS total_entregues,
    SUM(CASE WHEN o.is_delayed = 1 THEN 1 ELSE 0 END) AS total_atrasados,
    ROUND(
        100.0 * SUM(CASE WHEN o.is_delayed = 0 THEN 1 ELSE 0 END) / COUNT(*),
        2
    ) AS pct_no_prazo,
    ROUND(
        COALESCE(AVG(CASE WHEN o.is_delayed = 1 THEN o.delay_days END), 0),
        2
    ) AS media_dias_atraso
FROM refined_orders o
INNER JOIN refined_customers c
    ON o.customer_id = c.customer_id
WHERE o.order_status = 'delivered'
GROUP BY c.state
ORDER BY pct_no_prazo ASC;
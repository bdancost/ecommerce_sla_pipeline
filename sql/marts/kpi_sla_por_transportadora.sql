DROP TABLE IF EXISTS mart_kpi_sla_por_transportadora;

CREATE TABLE mart_kpi_sla_por_transportadora AS
SELECT
    carrier,
    COUNT(*) AS total_entregues,
    SUM(CASE WHEN is_delayed = 1 THEN 1 ELSE 0 END) AS total_atrasados,
    ROUND(
        100.0 * SUM(CASE WHEN is_delayed = 0 THEN 1 ELSE 0 END) / COUNT(*),
        2
    ) AS pct_no_prazo,
    ROUND(
        COALESCE(AVG(CASE WHEN is_delayed = 1 THEN delay_days END), 0),
        2
    ) AS media_dias_atraso
FROM refined_orders
WHERE order_status = 'delivered'
GROUP BY carrier
ORDER BY pct_no_prazo DESC;
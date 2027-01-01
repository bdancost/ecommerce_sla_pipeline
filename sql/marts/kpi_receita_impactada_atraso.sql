DROP TABLE IF EXISTS mart_kpi_receita_impactada_atraso;

CREATE TABLE mart_kpi_receita_impactada_atraso AS
SELECT
    p.category,
    COUNT(DISTINCT o.order_id) AS pedidos_entregues,
    ROUND(SUM(oi.net_item_value), 2) AS receita_total,
    ROUND(
        SUM(CASE WHEN o.is_delayed = 1 THEN oi.net_item_value ELSE 0 END),
        2
    ) AS receita_atrasada,
    ROUND(
        100.0 * SUM(CASE WHEN o.is_delayed = 1 THEN oi.net_item_value ELSE 0 END)
        / SUM(oi.net_item_value),
        2
    ) AS pct_receita_atrasada
FROM refined_orders o
INNER JOIN refined_order_items oi
    ON o.order_id = oi.order_id
INNER JOIN refined_products p
    ON oi.product_id = p.product_id
WHERE o.order_status = 'delivered'
GROUP BY p.category
ORDER BY receita_atrasada DESC;
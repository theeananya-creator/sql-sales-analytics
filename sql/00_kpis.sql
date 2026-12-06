-- Headline KPIs
SELECT ROUND(SUM(oi.quantity * p.unit_price * (1 - o.discount)), 2) AS revenue,
       ROUND(SUM(oi.quantity * (p.unit_price * (1 - o.discount) - p.unit_cost)), 2) AS profit,
       COUNT(DISTINCT o.order_id)    AS orders,
       COUNT(DISTINCT o.customer_id) AS customers
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
JOIN products p     ON p.product_id = oi.product_id;

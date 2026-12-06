-- Q5: Do discounts hurt profitability?
-- Techniques: aggregation, CASE, margin calculation
SELECT ROUND(o.discount * 100) AS discount_pct,
       COUNT(DISTINCT o.order_id) AS orders,
       ROUND(SUM(oi.quantity * p.unit_price * (1 - o.discount)), 2) AS revenue,
       ROUND(SUM(oi.quantity * (p.unit_price * (1 - o.discount) - p.unit_cost)), 2) AS profit,
       ROUND(100.0 * SUM(oi.quantity * (p.unit_price * (1 - o.discount) - p.unit_cost))
             / SUM(oi.quantity * p.unit_price * (1 - o.discount)), 2) AS margin_pct
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
JOIN products p     ON p.product_id = oi.product_id
GROUP BY o.discount
ORDER BY discount_pct;

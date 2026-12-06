-- Q2: Which products generate the most profit?
-- Techniques: multi-table JOIN, aggregation, RANK window function
SELECT p.product_name,
       p.category,
       ROUND(SUM(oi.quantity * p.unit_price * (1 - o.discount)), 2)                  AS revenue,
       ROUND(SUM(oi.quantity * (p.unit_price * (1 - o.discount) - p.unit_cost)), 2)  AS profit,
       RANK() OVER (ORDER BY SUM(oi.quantity * (p.unit_price * (1 - o.discount) - p.unit_cost)) DESC) AS profit_rank
FROM order_items oi
JOIN orders o   ON o.order_id = oi.order_id
JOIN products p ON p.product_id = oi.product_id
GROUP BY p.product_id
ORDER BY profit_rank
LIMIT 10;

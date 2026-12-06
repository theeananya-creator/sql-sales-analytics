-- Q3: Which region x category combinations drive revenue?
-- Techniques: JOINs across 4 tables, GROUP BY
SELECT c.region,
       p.category,
       ROUND(SUM(oi.quantity * p.unit_price * (1 - o.discount)), 2) AS revenue
FROM orders o
JOIN customers c    ON c.customer_id = o.customer_id
JOIN order_items oi ON oi.order_id   = o.order_id
JOIN products p     ON p.product_id  = oi.product_id
GROUP BY c.region, p.category
ORDER BY c.region, revenue DESC;

-- Q4: Who are the high-value customers?
-- Techniques: CTEs, subquery vs. average, NTILE for spend quartiles
WITH customer_spend AS (
    SELECT c.customer_id, c.segment,
           COUNT(DISTINCT o.order_id) AS orders,
           SUM(oi.quantity * p.unit_price * (1 - o.discount)) AS total_spend
    FROM customers c
    JOIN orders o       ON o.customer_id = c.customer_id
    JOIN order_items oi ON oi.order_id   = o.order_id
    JOIN products p     ON p.product_id  = oi.product_id
    GROUP BY c.customer_id
),
ranked AS (
    SELECT *, NTILE(4) OVER (ORDER BY total_spend DESC) AS spend_quartile
    FROM customer_spend
)
SELECT segment,
       COUNT(*)                         AS customers,
       ROUND(AVG(total_spend), 2)       AS avg_spend,
       SUM(CASE WHEN spend_quartile = 1 THEN 1 ELSE 0 END) AS top_quartile_customers,
       SUM(CASE WHEN total_spend > (SELECT AVG(total_spend) FROM customer_spend) THEN 1 ELSE 0 END) AS above_avg_customers
FROM ranked
GROUP BY segment
ORDER BY avg_spend DESC;

-- Q1: How is revenue trending, and what is month-over-month growth?
-- Techniques: CTE, JOIN, aggregation, LAG window function
WITH monthly AS (
    SELECT strftime('%Y-%m', o.order_date)                          AS month,
           SUM(oi.quantity * p.unit_price * (1 - o.discount))       AS revenue
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    JOIN products p     ON p.product_id = oi.product_id
    GROUP BY 1
)
SELECT month,
       ROUND(revenue, 2) AS revenue,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month))
             / LAG(revenue) OVER (ORDER BY month), 2) AS mom_growth_pct
FROM monthly
ORDER BY month;

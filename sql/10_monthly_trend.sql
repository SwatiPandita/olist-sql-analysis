-- Q9: Monthly KPIs by PURCHASE month (delivered orders only).
-- Check order counts before reading a rate: some months may be very small.
WITH monthly AS (
    SELECT strftime('%Y-%m', purchase_ts)        AS purchase_month,
           COUNT(*)                              AS delivered_orders,
           SUM(delay_days > 0)                   AS late_orders,
           COUNT(review_score)                   AS reviewed_orders,
           SUM(review_score <= 2)                AS low_reviews
    FROM order_facts
    GROUP BY purchase_month
)
SELECT purchase_month, delivered_orders, late_orders,
       ROUND(100.0 * late_orders / delivered_orders, 1)          AS late_pct,
       reviewed_orders,
       ROUND(100.0 * low_reviews / NULLIF(reviewed_orders, 0), 1) AS low_review_pct
FROM monthly
ORDER BY purchase_month;

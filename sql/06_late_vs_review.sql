-- Does late delivery hurt reviews?
SELECT CASE WHEN delivered_at <= estimated_at THEN 'on time'
            WHEN delivered_at <= estimated_at + INTERVAL 7 DAY THEN 'late ≤ 7 days'
            ELSE 'late > 7 days' END AS delivery,
       COUNT(*) AS orders, AVG(r.review_score) AS avg_review,
       AVG(CASE WHEN r.review_score <= 2 THEN 1 ELSE 0 END) AS share_bad
FROM orders o JOIN reviews r USING (order_id)
WHERE order_status = 'delivered' AND delivered_at IS NOT NULL
GROUP BY delivery ORDER BY avg_review DESC;

-- Daily revenue around the peak month: is the "drop" really a one-off spike before it?
SELECT CAST(purchased_at AS DATE) AS day, SUM(revenue) AS revenue, COUNT(*) AS orders
FROM sales WHERE purchased_at BETWEEN TIMESTAMP '{before}' AND TIMESTAMP '{after}' + INTERVAL 1 MONTH
GROUP BY day ORDER BY day;

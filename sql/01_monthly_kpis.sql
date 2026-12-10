-- Monthly KPIs with month-over-month change (window functions).
WITH m AS (
    SELECT month,
           SUM(revenue)                         AS revenue,
           COUNT(*)                             AS orders,
           COUNT(DISTINCT customer_unique_id)   AS customers,
           SUM(revenue) / COUNT(*)              AS aov
    FROM sales
    WHERE month BETWEEN DATE '2017-01-01' AND DATE '2018-08-01'   -- full months only
    GROUP BY month
)
SELECT *,
       revenue / LAG(revenue) OVER (ORDER BY month) - 1            AS revenue_mom,
       orders  / LAG(orders)  OVER (ORDER BY month) - 1            AS orders_mom,
       AVG(revenue) OVER (ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS revenue_3m_avg
FROM m ORDER BY month;

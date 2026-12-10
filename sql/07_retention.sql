-- Cohorts by first-purchase month; share of customers who buy again within 30/90/180 days
-- of their first order.
WITH firsts AS (
    SELECT customer_unique_id, MIN(purchased_at) AS first_at
    FROM sales GROUP BY customer_unique_id
), nexts AS (
    SELECT f.customer_unique_id, f.first_at, date_trunc('month', f.first_at) AS cohort,
           MIN(s.purchased_at) FILTER (WHERE s.purchased_at > f.first_at + INTERVAL 1 HOUR) AS next_at
    FROM firsts f JOIN sales s USING (customer_unique_id)
    GROUP BY ALL
)
SELECT cohort, COUNT(*) AS customers,
       AVG(CASE WHEN date_diff('day', first_at, next_at) <= 30  THEN 1 ELSE 0 END) AS r30,
       AVG(CASE WHEN date_diff('day', first_at, next_at) <= 90  THEN 1 ELSE 0 END) AS r90,
       AVG(CASE WHEN date_diff('day', first_at, next_at) <= 180 THEN 1 ELSE 0 END) AS r180
FROM nexts
WHERE cohort BETWEEN DATE '2017-01-01' AND DATE '2018-02-01'      -- 180 days of follow-up exist
GROUP BY cohort ORDER BY cohort;

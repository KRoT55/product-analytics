-- Revenue by category in two months and each category's share of the total change.
WITH c AS (
    SELECT i.category,
           SUM(i.price + i.freight_value) FILTER (WHERE s.month = DATE '{before}') AS before,
           SUM(i.price + i.freight_value) FILTER (WHERE s.month = DATE '{after}')  AS after
    FROM sales s JOIN items i USING (order_id)
    WHERE s.month IN (DATE '{before}', DATE '{after}')
    GROUP BY i.category
)
SELECT category, COALESCE(before, 0) AS before, COALESCE(after, 0) AS after,
       COALESCE(after, 0) - COALESCE(before, 0) AS delta,
       (COALESCE(after, 0) - COALESCE(before, 0))
         / SUM(COALESCE(after, 0) - COALESCE(before, 0)) OVER () AS share_of_change
FROM c ORDER BY delta;

SELECT state,
       SUM(revenue) FILTER (WHERE month = DATE '{before}') AS before,
       SUM(revenue) FILTER (WHERE month = DATE '{after}')  AS after,
       SUM(revenue) FILTER (WHERE month = DATE '{after}') - SUM(revenue) FILTER (WHERE month = DATE '{before}') AS delta
FROM sales WHERE month IN (DATE '{before}', DATE '{after}')
GROUP BY state ORDER BY delta;

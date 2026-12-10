-- Order lifecycle funnel: placed → approved → shipped → delivered → on time → 4+ star review.
SELECT
    COUNT(*)                                                         AS placed,
    COUNT(approved_at)                                               AS approved,
    COUNT(shipped_at)                                                AS shipped,
    COUNT(*) FILTER (WHERE order_status = 'delivered')               AS delivered,
    COUNT(*) FILTER (WHERE order_status = 'delivered' AND delivered_at <= estimated_at) AS on_time,
    COUNT(*) FILTER (WHERE order_status = 'delivered' AND r.review_score >= 4)          AS happy
FROM orders o LEFT JOIN reviews r USING (order_id)
WHERE purchased_at BETWEEN TIMESTAMP '2017-01-01' AND TIMESTAMP '2018-08-31';

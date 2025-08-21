SELECT
    status,
    COUNT(*)              AS orders_count,
    SUM(total_amount)     AS total_revenue
FROM
    fact_orders
GROUP BY
    status
ORDER BY
    orders_count DESC;
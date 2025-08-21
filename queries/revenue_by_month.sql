SELECT
    order_yyyymm       AS month,
    SUM(total_amount)  AS total_revenue
FROM
    fact_orders
GROUP BY
    order_yyyymm
ORDER BY
    order_yyyymm;
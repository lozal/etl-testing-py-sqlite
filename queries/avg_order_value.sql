SELECT
    order_yyyymm       AS month,
    AVG(total_amount)  AS avg_order_value
FROM
    fact_orders
GROUP BY
    order_yyyymm
ORDER BY
    order_yyyymm;
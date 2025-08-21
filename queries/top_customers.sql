SELECT
    first_name || ' ' || last_name AS customer_name,
    COUNT(order_id)                AS orders_count,
    SUM(total_amount)              AS total_spent
FROM
    fact_orders
GROUP BY
    customer_id, first_name, last_name
ORDER BY
    total_spent DESC
LIMIT 10;
SELECT i.model_code,SUM(i.ordered_qty) AS ordered_qty
FROM mmm_local.customer_order o
JOIN mmm_local.order_item i USING(order_no)
WHERE o.registered_on=DATE '2026-12-01'
GROUP BY i.model_code
ORDER BY i.model_code;

SELECT i.model_code,SUM(i.quantity) AS ordered_qty
FROM vaxge_0141.customer_order o
JOIN vaxge_0141.order_item i USING(order_no)
WHERE o.registered_on=DATE '2026-12-01'
GROUP BY i.model_code
ORDER BY i.model_code;

WITH balance AS (
    SELECT i.order_no, i.model_code, i.quantity - COUNT(s.serial_no) AS remaining_qty
    FROM vaxge_0141.order_item i
    LEFT JOIN vaxge_0141.shipment_vehicle s
        ON s.order_no = i.order_no AND s.model_code = i.model_code
    WHERE i.order_no = 7001
    GROUP BY i.order_no, i.model_code, i.quantity
)
SELECT order_no, COUNT(*) AS outstanding_lines, SUM(remaining_qty) AS outstanding_units
FROM balance
WHERE remaining_qty > 0
GROUP BY order_no;

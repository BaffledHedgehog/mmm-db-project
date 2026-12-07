-- How many order lines still await shipment, and how many units remain?
SELECT order_no,
       COUNT(*) FILTER(WHERE remaining_qty > 0) AS outstanding_lines,
       SUM(remaining_qty) AS outstanding_units
FROM mmm_local.order_fulfillment
WHERE order_no=7001
GROUP BY order_no;

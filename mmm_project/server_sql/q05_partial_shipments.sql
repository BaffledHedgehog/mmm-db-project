WITH batches AS (
    SELECT order_no, model_code, shipment_no, COUNT(*) AS batch_qty
    FROM vaxge_0141.shipment_vehicle
    GROUP BY order_no, model_code, shipment_no
), detail AS (
    SELECT i.order_no, i.model_code, i.quantity AS ordered_qty,
           s.shipped_on, b.shipment_no, COALESCE(b.batch_qty,0) AS batch_qty
    FROM vaxge_0141.order_item i
    LEFT JOIN batches b ON b.order_no = i.order_no AND b.model_code = i.model_code
    LEFT JOIN vaxge_0141.shipment s ON s.shipment_no = b.shipment_no
    WHERE i.order_no = 7001
), progress AS (
    SELECT *, SUM(batch_qty) OVER (
        PARTITION BY order_no, model_code
        ORDER BY shipped_on, shipment_no
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS shipped_to_date
    FROM detail
)
SELECT order_no, model_code, ordered_qty, shipped_on, shipment_no,
       batch_qty, shipped_to_date, ordered_qty - shipped_to_date AS remaining_qty
FROM progress
ORDER BY model_code, shipped_on, shipment_no;

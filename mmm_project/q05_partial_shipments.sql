WITH batches AS (
    SELECT order_no,line_no,shipment_no,COUNT(*)::integer AS batch_qty
    FROM mmm_local.shipment_unit
    GROUP BY order_no,line_no,shipment_no
), detail AS (
    SELECT i.order_no,i.line_no,i.model_code,i.ordered_qty,
           s.shipped_on,b.shipment_no,COALESCE(b.batch_qty,0) AS batch_qty
    FROM mmm_local.order_item i
    LEFT JOIN batches b USING(order_no,line_no)
    LEFT JOIN mmm_local.shipment s ON s.shipment_no=b.shipment_no
    WHERE i.order_no=7001
), progress AS (
    SELECT *,SUM(batch_qty) OVER (
        PARTITION BY order_no,line_no
        ORDER BY shipped_on,shipment_no
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS shipped_to_date
    FROM detail
)
SELECT order_no,line_no,model_code,ordered_qty,shipped_on,shipment_no,batch_qty,
       shipped_to_date,ordered_qty-shipped_to_date AS remaining_qty
FROM progress
ORDER BY line_no,shipped_on NULLS LAST,shipment_no NULLS LAST;

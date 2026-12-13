-- Возвращаем только вторую партию перед записью видео.
DELETE FROM vaxge_0141.shipment_vehicle WHERE shipment_no = 1002;
DELETE FROM vaxge_0141.shipment WHERE shipment_no = 1002 AND order_no = 7001;
UPDATE vaxge_0141.vehicle SET in_stock = true
WHERE model_code = '001' AND serial_no IN ('TR-0003','TR-0004','TR-0005');

SET search_path TO mmm_local, public;
-- По позиции осталось 8 изделий, на складе есть 8. Отгружаем еще 3.
INSERT INTO shipment VALUES (1002,7001,DATE '2026-12-02');
INSERT INTO shipment_vehicle VALUES
('001','TR-0003',1002,7001),('001','TR-0004',1002,7001),('001','TR-0005',1002,7001);
UPDATE vehicle SET in_stock = false
WHERE model_code = '001' AND serial_no IN ('TR-0003','TR-0004','TR-0005');

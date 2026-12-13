INSERT INTO vaxge_0141.product_model VALUES
('001','Вездеход',1200,true),('002','Автомобиль',950,true),
('003','Поезд',1600,true),('004','Опытная модель',1800,false);
INSERT INTO vaxge_0141.material VALUES
('BAT','Аккумулятор','шт',30,10),('POL','Полимер','кг',100,20),('WIRE','Провод','м',200,30);
INSERT INTO vaxge_0141.model_material VALUES
('001','BAT',1),('001','POL',2.5),('001','WIRE',3),
('002','BAT',1),('002','POL',2),('002','WIRE',2),
('003','BAT',1),('003','POL',3),('003','WIRE',4);
INSERT INTO vaxge_0141.assembly_line VALUES (1,'Линия 1'),(2,'Линия 2'),(3,'Линия 3');
INSERT INTO vaxge_0141.production_plan VALUES
('2026-12-01',1,'001',4),('2026-12-01',2,'001',6),
('2026-12-02',1,'001',5),('2026-12-02',2,'002',8),
('2026-12-03',1,'001',7),('2026-12-03',2,'001',3),
('2026-12-04',1,'001',99);
INSERT INTO vaxge_0141.material_issue VALUES
(1,'BAT','2026-12-01',1,4),(2,'POL','2026-12-01',1,10),(3,'WIRE','2026-12-01',1,12);
UPDATE vaxge_0141.material SET stock_qty = stock_qty - 4 WHERE material_code = 'BAT';
UPDATE vaxge_0141.material SET stock_qty = stock_qty - 10 WHERE material_code = 'POL';
UPDATE vaxge_0141.material SET stock_qty = stock_qty - 12 WHERE material_code = 'WIRE';
INSERT INTO vaxge_0141.retailer VALUES
(1,'Игрушки Север','12 Lake Street, Boston','+1-555-0101','Ann Smith'),
(2,'Каталог Юг','45 Palm Avenue, Miami','+1-555-0102','Bob Jones');
INSERT INTO vaxge_0141.customer_order VALUES
(7001,1,'2026-12-01'),(7002,2,'2026-12-01'),(7003,1,'2026-12-02');
INSERT INTO vaxge_0141.order_item VALUES
(7001,'001',10,1150),(7001,'002',4,900),(7002,'001',6,1200),(7003,'001',8,1180);
INSERT INTO vaxge_0141.vehicle VALUES
('001','TR-0001','2026-11-25',false,true),('001','TR-0002','2026-11-25',false,true),
('001','TR-0003','2026-11-25',false,true),('001','TR-0004','2026-11-25',false,true),
('001','TR-0005','2026-11-25',false,true),('001','TR-0006','2026-11-25',false,true),
('001','TR-0007','2026-11-25',false,true),('001','TR-0008','2026-11-25',false,true),
('001','TR-0009','2026-11-25',false,true),('001','TR-0010','2026-11-25',false,true),
('002','SP-0001','2026-11-25',false,true),('002','SP-0002','2026-11-25',false,true),
('002','SP-0003','2026-11-25',false,true),('002','SP-OLD','2026-10-10',false,false),
('004','PROTO-01','2026-10-01',true,false);
INSERT INTO vaxge_0141.shipment VALUES (1001,7001,'2026-12-02');
INSERT INTO vaxge_0141.shipment_vehicle VALUES
('001','TR-0001',1001,7001),('001','TR-0002',1001,7001);
UPDATE vaxge_0141.vehicle SET in_stock = false
WHERE model_code = '001' AND serial_no IN ('TR-0001','TR-0002');
INSERT INTO vaxge_0141.buyer VALUES
(1,'Анна Смирнова','1 Oak Street, Boston','+1-555-0201'),
(2,'Борис Орлов','2 Pine Street, Miami','+1-555-0202');
INSERT INTO vaxge_0141.registration VALUES
('001','TR-0001',1,1,'2026-12-03',5,'женский','мать'),
('002','SP-OLD',2,2,'2026-10-20',6,'мужской','дедушка');
INSERT INTO vaxge_0141.fault_type VALUES
('BATTERY','Аккумулятор не заряжается'),('STEERING','Неисправность руля');
INSERT INTO vaxge_0141.complaint VALUES
(1,'001','TR-0001','2026-12-05 10:00','BATTERY','Анна Смирнова','+1-555-0201','Не заряжается','Обмен в магазине',NULL),
(2,'002','SP-OLD','2026-12-05 11:00','STEERING','Борис Орлов','+1-555-0202','Трудно поворачивать руль','Сервис','Сервис Север, 10 Service Road');
INSERT INTO vaxge_0141.product_test VALUES
(1,'004','PROTO-01','2026-10-05 09:00','Стенд','Робот','Проверка торможения','Пройдено'),
(2,'004','PROTO-01','2026-10-10 10:00','Площадка','Ребенок, 5 лет','Езда по разным покрытиям','Нужно усилить крепление сиденья');

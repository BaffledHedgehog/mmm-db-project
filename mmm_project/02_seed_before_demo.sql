SET search_path TO mmm_local, public;
INSERT INTO product_model VALUES
('001','MMM Trail — вездеход',1200,true),
('002','MMM Sprint — автомобиль',950,true),
('003','MMM Rail — поезд',1600,true),
('004','MMM Future — опытная модель',1800,false);
INSERT INTO retailer VALUES
(1,'Игрушки Север','12 Lake Street','Boston','MA','02101','+1-555-0101',NULL,'Ann','Smith'),
(2,'Каталог Юг','45 Palm Avenue','Miami','FL','33101','+1-555-0102',NULL,'Bob','Jones');
INSERT INTO salesperson VALUES(1,'Иван Петров','Север'),(2,'Мария Орлова','Юг');
INSERT INTO customer_order VALUES
(7001,1,'2026-12-01',1,'representative','12 Lake Street, Boston'),
(7002,2,'2026-12-01',2,'online','45 Palm Avenue, Miami'),
(7003,1,'2026-12-02',NULL,'phone','12 Lake Street, Boston');
INSERT INTO order_item VALUES
(7001,1,'001',10,1150),(7001,2,'002',4,900),
(7002,1,'001',6,1200),(7003,1,'001',8,1180);
INSERT INTO assembly_line VALUES(1,'Линия 1'),(2,'Линия 2'),(3,'Линия 3');
INSERT INTO production_plan VALUES
('2026-12-01',1,'001',4),('2026-12-01',2,'001',6),
('2026-12-02',1,'001',5),('2026-12-02',2,'002',8),
('2026-12-03',1,'001',7),('2026-12-03',2,'001',3),
('2026-12-04',1,'001',99);
INSERT INTO material VALUES
('BAT','Аккумулятор','шт',10),('POL','Полимер','кг',20),('WIRE','Провод','м',30);
INSERT INTO bill_of_material VALUES
('001','BAT',1),('001','POL',2.5),('001','WIRE',3),
('002','BAT',1),('002','POL',2),('002','WIRE',2),
('003','BAT',1),('003','POL',3),('003','WIRE',4);
INSERT INTO material_movement(material_code,moved_on,signed_qty,reason) VALUES
('BAT','2026-11-30',30,'opening'),('POL','2026-11-30',100,'opening'),('WIRE','2026-11-30',200,'opening');
INSERT INTO material_movement(material_code,moved_on,signed_qty,reason,plan_date,line_no) VALUES
('BAT','2026-12-01',-4,'issue','2026-12-01',1),
('POL','2026-12-01',-10,'issue','2026-12-01',1),
('WIRE','2026-12-01',-12,'issue','2026-12-01',1);
INSERT INTO vehicle_unit(model_code,serial_no,manufactured_on)
SELECT '001','TR-'||lpad(n::text,4,'0'),'2026-11-25'::date FROM generate_series(1,10) n;
INSERT INTO vehicle_unit(model_code,serial_no,manufactured_on)
SELECT '002','SP-'||lpad(n::text,4,'0'),'2026-11-25'::date FROM generate_series(1,3) n;
INSERT INTO inventory_receipt
SELECT model_code,serial_no,'2026-11-26'::date,'Склад A' FROM vehicle_unit;
-- Legacy sold unit: tracked by serial, without a new warehouse receipt.
INSERT INTO vehicle_unit VALUES('002','SP-LEGACY','2026-10-10',false),('004','PROTO-01','2026-10-01',true);
-- First partial shipment is already recorded before the video.
SELECT ship_order_item(1001,7001,1,'2026-12-02',2);
INSERT INTO registered_owner VALUES
(1,'Анна','Смирнова','1 Oak Street','Boston','MA','02101','+1-555-0201','ann@example.test'),
(2,'Борис','Орлов','2 Pine Street','Miami','FL','33101','+1-555-0202','boris@example.test');
INSERT INTO primary_user VALUES(1,'Вера','2021-05-01','female'),(2,'Глеб','2020-06-02','male');
INSERT INTO product_registration VALUES
('001','TR-0001',1,1,1,'2026-12-03','2026-12-04',5,'parent'),
('002','SP-LEGACY',2,2,2,'2026-10-20','2026-10-22',6,'grandparent');
INSERT INTO survey_option VALUES
('SRC-CATALOG','source','Каталог'),('SRC-FRIEND','source','Совет друга'),
('WHY-SAFETY','purchase_reason','Безопасность'),('WHY-COLOR','purchase_reason','Цвет');
INSERT INTO registration_answer VALUES
('001','TR-0001','SRC-CATALOG',NULL),('001','TR-0001','WHY-SAFETY',NULL),
('002','SP-LEGACY','SRC-FRIEND',NULL),('002','SP-LEGACY','WHY-COLOR',NULL);
INSERT INTO fault_type VALUES('BATTERY','Аккумулятор не заряжается'),('STEERING','Неисправность рулевого управления');
INSERT INTO service_center VALUES(1,'Сервис Север','10 Service Road, Boston','+1-555-0301');
INSERT INTO support_ticket VALUES
(1,'001','TR-0001','2026-12-05 10:00+03','Анна','Смирнова','+1-555-0201','1 Oak Street, Boston','BATTERY','Не заряжается после поездки','exchange',NULL),
(2,'002','SP-LEGACY','2026-12-05 11:00+03','Борис','Орлов','+1-555-0202','2 Pine Street, Miami','STEERING','Тугой поворот руля','service',1);
INSERT INTO test_type VALUES('BRAKE','Торможение'),('DURABILITY','Ресурсное испытание');
INSERT INTO product_test VALUES
(1,'004','PROTO-01','2026-10-05 09:00+03','Испытательный стенд','BRAKE','Проверка остановки на уклоне','Пройдено','robot',NULL),
(2,'004','PROTO-01','2026-10-10 10:00+03','Закрытая площадка','DURABILITY','Езда по разным покрытиям','Требуется усилить крепление сиденья','child',1);

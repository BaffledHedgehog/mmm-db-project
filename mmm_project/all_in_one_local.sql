CREATE SCHEMA mmm_local;
SET search_path TO mmm_local, public;

CREATE TABLE product_model (
    model_code varchar(3) PRIMARY KEY,
    model_name text NOT NULL,
    price numeric(10,2) NOT NULL CHECK (price >= 0),
    in_catalog boolean NOT NULL
);
CREATE TABLE material (
    material_code text PRIMARY KEY,
    material_name text NOT NULL,
    unit text NOT NULL,
    stock_qty numeric(10,2) NOT NULL CHECK (stock_qty >= 0),
    reorder_point numeric(10,2) NOT NULL CHECK (reorder_point >= 0)
);
CREATE TABLE model_material (
    model_code varchar(3) REFERENCES product_model,
    material_code text REFERENCES material,
    qty_per_unit numeric(10,2) NOT NULL CHECK (qty_per_unit > 0),
    PRIMARY KEY (model_code, material_code)
);
CREATE TABLE assembly_line (
    line_no integer PRIMARY KEY,
    line_name text NOT NULL
);
CREATE TABLE production_plan (
    plan_date date,
    line_no integer REFERENCES assembly_line,
    model_code varchar(3) NOT NULL REFERENCES product_model,
    planned_qty integer NOT NULL CHECK (planned_qty > 0),
    PRIMARY KEY (plan_date, line_no)
);
CREATE TABLE material_issue (
    issue_id integer PRIMARY KEY,
    material_code text NOT NULL REFERENCES material,
    plan_date date NOT NULL,
    line_no integer NOT NULL,
    quantity numeric(10,2) NOT NULL CHECK (quantity > 0),
    FOREIGN KEY (plan_date, line_no) REFERENCES production_plan
);
CREATE TABLE retailer (
    retailer_id integer PRIMARY KEY,
    retailer_name text NOT NULL,
    address text NOT NULL,
    phone text NOT NULL,
    contact_name text NOT NULL
);
CREATE TABLE customer_order (
    order_no integer PRIMARY KEY,
    retailer_id integer NOT NULL REFERENCES retailer,
    registered_on date NOT NULL
);
CREATE TABLE order_item (
    order_no integer REFERENCES customer_order,
    model_code varchar(3) REFERENCES product_model,
    quantity integer NOT NULL CHECK (quantity > 0),
    sale_price numeric(10,2) NOT NULL CHECK (sale_price >= 0),
    PRIMARY KEY (order_no, model_code)
);
CREATE TABLE vehicle (
    model_code varchar(3) REFERENCES product_model,
    serial_no text,
    made_on date NOT NULL,
    is_prototype boolean NOT NULL,
    in_stock boolean NOT NULL,
    PRIMARY KEY (model_code, serial_no),
    CHECK (is_prototype = false OR in_stock = false)
);
CREATE TABLE shipment (
    shipment_no integer PRIMARY KEY,
    order_no integer NOT NULL REFERENCES customer_order,
    shipped_on date NOT NULL,
    UNIQUE (shipment_no, order_no)
);
CREATE TABLE shipment_vehicle (
    model_code varchar(3),
    serial_no text,
    shipment_no integer NOT NULL,
    order_no integer NOT NULL,
    PRIMARY KEY (model_code, serial_no),
    FOREIGN KEY (model_code, serial_no) REFERENCES vehicle,
    FOREIGN KEY (order_no, model_code) REFERENCES order_item,
    FOREIGN KEY (shipment_no, order_no) REFERENCES shipment(shipment_no, order_no)
);
CREATE TABLE buyer (
    buyer_id integer PRIMARY KEY,
    buyer_name text NOT NULL,
    address text NOT NULL,
    phone text NOT NULL
);
CREATE TABLE registration (
    model_code varchar(3),
    serial_no text,
    buyer_id integer NOT NULL REFERENCES buyer,
    retailer_id integer NOT NULL REFERENCES retailer,
    bought_on date NOT NULL,
    child_age integer NOT NULL CHECK (child_age BETWEEN 0 AND 17),
    child_sex text NOT NULL,
    relation text NOT NULL,
    PRIMARY KEY (model_code, serial_no),
    FOREIGN KEY (model_code, serial_no) REFERENCES vehicle
);
CREATE TABLE fault_type (
    fault_code text PRIMARY KEY,
    fault_name text NOT NULL
);
CREATE TABLE complaint (
    complaint_id integer PRIMARY KEY,
    model_code varchar(3) NOT NULL,
    serial_no text NOT NULL,
    reported_at timestamp NOT NULL,
    fault_code text NOT NULL REFERENCES fault_type,
    caller_name text NOT NULL,
    caller_phone text NOT NULL,
    description text NOT NULL,
    decision text NOT NULL,
    service_center text,
    FOREIGN KEY (model_code, serial_no) REFERENCES vehicle
);
CREATE TABLE product_test (
    test_id integer PRIMARY KEY,
    model_code varchar(3) NOT NULL,
    serial_no text NOT NULL,
    tested_at timestamp NOT NULL,
    place text NOT NULL,
    tester text NOT NULL,
    description text NOT NULL,
    result text NOT NULL,
    FOREIGN KEY (model_code, serial_no) REFERENCES vehicle
);
SET search_path TO mmm_local, public;
INSERT INTO product_model VALUES
('001','Вездеход',1200,true),('002','Автомобиль',950,true),
('003','Поезд',1600,true),('004','Опытная модель',1800,false);
INSERT INTO material VALUES
('BAT','Аккумулятор','шт',30,10),('POL','Полимер','кг',100,20),('WIRE','Провод','м',200,30);
INSERT INTO model_material VALUES
('001','BAT',1),('001','POL',2.5),('001','WIRE',3),
('002','BAT',1),('002','POL',2),('002','WIRE',2),
('003','BAT',1),('003','POL',3),('003','WIRE',4);
INSERT INTO assembly_line VALUES (1,'Линия 1'),(2,'Линия 2'),(3,'Линия 3');
INSERT INTO production_plan VALUES
('2026-12-01',1,'001',4),('2026-12-01',2,'001',6),
('2026-12-02',1,'001',5),('2026-12-02',2,'002',8),
('2026-12-03',1,'001',7),('2026-12-03',2,'001',3),
('2026-12-04',1,'001',99);
INSERT INTO material_issue VALUES
(1,'BAT','2026-12-01',1,4),(2,'POL','2026-12-01',1,10),(3,'WIRE','2026-12-01',1,12);
UPDATE material SET stock_qty = stock_qty - 4 WHERE material_code = 'BAT';
UPDATE material SET stock_qty = stock_qty - 10 WHERE material_code = 'POL';
UPDATE material SET stock_qty = stock_qty - 12 WHERE material_code = 'WIRE';
INSERT INTO retailer VALUES
(1,'Игрушки Север','12 Lake Street, Boston','+1-555-0101','Ann Smith'),
(2,'Каталог Юг','45 Palm Avenue, Miami','+1-555-0102','Bob Jones');
INSERT INTO customer_order VALUES
(7001,1,'2026-12-01'),(7002,2,'2026-12-01'),(7003,1,'2026-12-02');
INSERT INTO order_item VALUES
(7001,'001',10,1150),(7001,'002',4,900),(7002,'001',6,1200),(7003,'001',8,1180);
INSERT INTO vehicle VALUES
('001','TR-0001','2026-11-25',false,true),('001','TR-0002','2026-11-25',false,true),
('001','TR-0003','2026-11-25',false,true),('001','TR-0004','2026-11-25',false,true),
('001','TR-0005','2026-11-25',false,true),('001','TR-0006','2026-11-25',false,true),
('001','TR-0007','2026-11-25',false,true),('001','TR-0008','2026-11-25',false,true),
('001','TR-0009','2026-11-25',false,true),('001','TR-0010','2026-11-25',false,true),
('002','SP-0001','2026-11-25',false,true),('002','SP-0002','2026-11-25',false,true),
('002','SP-0003','2026-11-25',false,true),('002','SP-OLD','2026-10-10',false,false),
('004','PROTO-01','2026-10-01',true,false);
INSERT INTO shipment VALUES (1001,7001,'2026-12-02');
INSERT INTO shipment_vehicle VALUES
('001','TR-0001',1001,7001),('001','TR-0002',1001,7001);
UPDATE vehicle SET in_stock = false
WHERE model_code = '001' AND serial_no IN ('TR-0001','TR-0002');
INSERT INTO buyer VALUES
(1,'Анна Смирнова','1 Oak Street, Boston','+1-555-0201'),
(2,'Борис Орлов','2 Pine Street, Miami','+1-555-0202');
INSERT INTO registration VALUES
('001','TR-0001',1,1,'2026-12-03',5,'женский','мать'),
('002','SP-OLD',2,2,'2026-10-20',6,'мужской','дедушка');
INSERT INTO fault_type VALUES
('BATTERY','Аккумулятор не заряжается'),('STEERING','Неисправность руля');
INSERT INTO complaint VALUES
(1,'001','TR-0001','2026-12-05 10:00','BATTERY','Анна Смирнова','+1-555-0201','Не заряжается','Обмен в магазине',NULL),
(2,'002','SP-OLD','2026-12-05 11:00','STEERING','Борис Орлов','+1-555-0202','Трудно поворачивать руль','Сервис','Сервис Север, 10 Service Road');
INSERT INTO product_test VALUES
(1,'004','PROTO-01','2026-10-05 09:00','Стенд','Робот','Проверка торможения','Пройдено'),
(2,'004','PROTO-01','2026-10-10 10:00','Площадка','Ребенок, 5 лет','Езда по разным покрытиям','Нужно усилить крепление сиденья');
SET search_path TO mmm_local, public;
-- По позиции осталось 8 изделий, на складе есть 8. Отгружаем еще 3.
INSERT INTO shipment VALUES (1002,7001,DATE '2026-12-02');
INSERT INTO shipment_vehicle VALUES
('001','TR-0003',1002,7001),('001','TR-0004',1002,7001),('001','TR-0005',1002,7001);
UPDATE vehicle SET in_stock = false
WHERE model_code = '001' AND serial_no IN ('TR-0003','TR-0004','TR-0005');

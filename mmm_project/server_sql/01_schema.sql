CREATE TABLE vaxge_0141.product_model (
    model_code varchar(3) PRIMARY KEY,
    model_name text NOT NULL,
    price numeric(10,2) NOT NULL CHECK (price >= 0),
    in_catalog boolean NOT NULL
);
CREATE TABLE vaxge_0141.material (
    material_code text PRIMARY KEY,
    material_name text NOT NULL,
    unit text NOT NULL,
    stock_qty numeric(10,2) NOT NULL CHECK (stock_qty >= 0),
    reorder_point numeric(10,2) NOT NULL CHECK (reorder_point >= 0)
);
CREATE TABLE vaxge_0141.model_material (
    model_code varchar(3) REFERENCES vaxge_0141.product_model,
    material_code text REFERENCES vaxge_0141.material,
    qty_per_unit numeric(10,2) NOT NULL CHECK (qty_per_unit > 0),
    PRIMARY KEY (model_code, material_code)
);
CREATE TABLE vaxge_0141.assembly_line (
    line_no integer PRIMARY KEY,
    line_name text NOT NULL
);
CREATE TABLE vaxge_0141.production_plan (
    plan_date date,
    line_no integer REFERENCES vaxge_0141.assembly_line,
    model_code varchar(3) NOT NULL REFERENCES vaxge_0141.product_model,
    planned_qty integer NOT NULL CHECK (planned_qty > 0),
    PRIMARY KEY (plan_date, line_no)
);
CREATE TABLE vaxge_0141.material_issue (
    issue_id integer PRIMARY KEY,
    material_code text NOT NULL REFERENCES vaxge_0141.material,
    plan_date date NOT NULL,
    line_no integer NOT NULL,
    quantity numeric(10,2) NOT NULL CHECK (quantity > 0),
    FOREIGN KEY (plan_date, line_no) REFERENCES vaxge_0141.production_plan
);
CREATE TABLE vaxge_0141.retailer (
    retailer_id integer PRIMARY KEY,
    retailer_name text NOT NULL,
    address text NOT NULL,
    phone text NOT NULL,
    contact_name text NOT NULL
);
CREATE TABLE vaxge_0141.customer_order (
    order_no integer PRIMARY KEY,
    retailer_id integer NOT NULL REFERENCES vaxge_0141.retailer,
    registered_on date NOT NULL
);
CREATE TABLE vaxge_0141.order_item (
    order_no integer REFERENCES vaxge_0141.customer_order,
    model_code varchar(3) REFERENCES vaxge_0141.product_model,
    quantity integer NOT NULL CHECK (quantity > 0),
    sale_price numeric(10,2) NOT NULL CHECK (sale_price >= 0),
    PRIMARY KEY (order_no, model_code)
);
CREATE TABLE vaxge_0141.vehicle (
    model_code varchar(3) REFERENCES vaxge_0141.product_model,
    serial_no text,
    made_on date NOT NULL,
    is_prototype boolean NOT NULL,
    in_stock boolean NOT NULL,
    PRIMARY KEY (model_code, serial_no),
    CHECK (is_prototype = false OR in_stock = false)
);
CREATE TABLE vaxge_0141.shipment (
    shipment_no integer PRIMARY KEY,
    order_no integer NOT NULL REFERENCES vaxge_0141.customer_order,
    shipped_on date NOT NULL,
    UNIQUE (shipment_no, order_no)
);
CREATE TABLE vaxge_0141.shipment_vehicle (
    model_code varchar(3),
    serial_no text,
    shipment_no integer NOT NULL,
    order_no integer NOT NULL,
    PRIMARY KEY (model_code, serial_no),
    FOREIGN KEY (model_code, serial_no) REFERENCES vaxge_0141.vehicle,
    FOREIGN KEY (order_no, model_code) REFERENCES vaxge_0141.order_item,
    FOREIGN KEY (shipment_no, order_no) REFERENCES vaxge_0141.shipment(shipment_no, order_no)
);
CREATE TABLE vaxge_0141.buyer (
    buyer_id integer PRIMARY KEY,
    buyer_name text NOT NULL,
    address text NOT NULL,
    phone text NOT NULL
);
CREATE TABLE vaxge_0141.registration (
    model_code varchar(3),
    serial_no text,
    buyer_id integer NOT NULL REFERENCES vaxge_0141.buyer,
    retailer_id integer NOT NULL REFERENCES vaxge_0141.retailer,
    bought_on date NOT NULL,
    child_age integer NOT NULL CHECK (child_age BETWEEN 0 AND 17),
    child_sex text NOT NULL,
    relation text NOT NULL,
    PRIMARY KEY (model_code, serial_no),
    FOREIGN KEY (model_code, serial_no) REFERENCES vaxge_0141.vehicle
);
CREATE TABLE vaxge_0141.fault_type (
    fault_code text PRIMARY KEY,
    fault_name text NOT NULL
);
CREATE TABLE vaxge_0141.complaint (
    complaint_id integer PRIMARY KEY,
    model_code varchar(3) NOT NULL,
    serial_no text NOT NULL,
    reported_at timestamp NOT NULL,
    fault_code text NOT NULL REFERENCES vaxge_0141.fault_type,
    caller_name text NOT NULL,
    caller_phone text NOT NULL,
    description text NOT NULL,
    decision text NOT NULL,
    service_center text,
    FOREIGN KEY (model_code, serial_no) REFERENCES vaxge_0141.vehicle
);
CREATE TABLE vaxge_0141.product_test (
    test_id integer PRIMARY KEY,
    model_code varchar(3) NOT NULL,
    serial_no text NOT NULL,
    tested_at timestamp NOT NULL,
    place text NOT NULL,
    tester text NOT NULL,
    description text NOT NULL,
    result text NOT NULL,
    FOREIGN KEY (model_code, serial_no) REFERENCES vaxge_0141.vehicle
);

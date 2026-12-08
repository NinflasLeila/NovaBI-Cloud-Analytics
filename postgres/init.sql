-- Dimensions
CREATE TABLE dim_customer (
    customer_id  INT PRIMARY KEY,
    first_name   VARCHAR(100),
    last_name    VARCHAR(100),
    email        VARCHAR(200),
    city         VARCHAR(100),
    country      VARCHAR(100),
    signup_date  DATE
);

CREATE TABLE dim_product (
    product_id    INT PRIMARY KEY,
    product_name  VARCHAR(200),
    category      VARCHAR(100),
    unit_price    NUMERIC(10,2)
);

CREATE TABLE dim_date (
    date_key   INT PRIMARY KEY,   -- format yyyymmdd
    full_date  DATE,
    year       INT,
    quarter    INT,
    month      INT,
    day        INT,
    day_name   VARCHAR(20)
);

-- Faits
CREATE TABLE fact_sales (
    sale_id       INT PRIMARY KEY,
    date_key      INT,
    customer_id   INT,
    product_id    INT,
    quantity      INT,
    unit_price    NUMERIC(10,2),
    total_amount  NUMERIC(12,2)
);

CREATE TABLE fact_stock (
    date_key           INT,
    product_id         INT,
    warehouse          VARCHAR(100),
    quantity_in_stock  INT,
    PRIMARY KEY (date_key, product_id, warehouse)
);

CREATE SCHEMA IF NOT EXISTS serving;

CREATE TABLE IF NOT EXISTS serving.agg_daily_revenue (
    order_date DATE PRIMARY KEY,
    total_orders BIGINT,
    total_revenue NUMERIC(18, 2),
    avg_order_value NUMERIC(18, 2),
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS serving.agg_product_sales (
    product_id TEXT,
    product_name TEXT,
    category TEXT,
    order_date DATE,
    quantity_sold BIGINT,
    revenue NUMERIC(18, 2),
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (product_id, order_date)
);

CREATE TABLE IF NOT EXISTS serving.agg_customer_lifetime_value (
    customer_id TEXT PRIMARY KEY,
    customer_email TEXT,
    total_orders BIGINT,
    lifetime_revenue NUMERIC(18, 2),
    first_order_ts TIMESTAMP,
    last_order_ts TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
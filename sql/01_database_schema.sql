-- ZippTo Night Owl Analytics: PostgreSQL Normalized Schema (Day 3)
-- Database: zippto_night_owl

DROP TABLE IF EXISTS store_night_calendar CASCADE;
DROP TABLE IF EXISTS orders CASCADE;
DROP TABLE IF EXISTS experiment_assignment CASCADE;
DROP TABLE IF EXISTS rider_hourly_cost CASCADE;
DROP TABLE IF EXISTS riders CASCADE;
DROP TABLE IF EXISTS stores CASCADE;
DROP TABLE IF EXISTS customers CASCADE;

CREATE TABLE customers (
    customer_id VARCHAR(20) PRIMARY KEY,
    city        VARCHAR(50) NOT NULL,
    signup_date DATE        NOT NULL
);

CREATE TABLE stores (
    store_id      VARCHAR(20) PRIMARY KEY,
    city          VARCHAR(50) NOT NULL,
    night_enabled BOOLEAN     NOT NULL
);

CREATE TABLE riders (
    rider_id VARCHAR(20) PRIMARY KEY,
    city     VARCHAR(50) NOT NULL
);

CREATE TABLE rider_hourly_cost (
    hour                 SMALLINT      PRIMARY KEY CHECK (hour BETWEEN 0 AND 23),
    rider_cost_per_order NUMERIC(10,2) NOT NULL CHECK (rider_cost_per_order >= 0)
);

CREATE TABLE experiment_assignment (
    customer_id      VARCHAR(20) PRIMARY KEY REFERENCES customers(customer_id),
    experiment_group VARCHAR(30) NOT NULL,
    assigned_at      DATE        NOT NULL
);

CREATE TABLE orders (
    order_id                       VARCHAR(20)   PRIMARY KEY,
    customer_id                    VARCHAR(20)   NOT NULL REFERENCES customers(customer_id),
    store_id                       VARCHAR(20)   NOT NULL REFERENCES stores(store_id),
    rider_id                       VARCHAR(20)   NOT NULL REFERENCES riders(rider_id),
    city                           VARCHAR(50)   NOT NULL,
    created_at_ist                 TIMESTAMPTZ   NOT NULL,
    source_system                  VARCHAR(30)   NOT NULL,
    status                         VARCHAR(20)   NOT NULL,
    gmv                            NUMERIC(12,2) NOT NULL,
    discount                       NUMERIC(10,2) NOT NULL CHECK (discount >= 0),
    delivery_fee                   NUMERIC(10,2) NOT NULL CHECK (delivery_fee >= 0),
    promo_code                     VARCHAR(30)   NOT NULL,
    promised_minutes               SMALLINT      NOT NULL,
    delivered_minutes              NUMERIC(6,2),
    is_test                        BOOLEAN       NOT NULL,
    order_date                     DATE          NOT NULL,
    order_hour                     SMALLINT      NOT NULL REFERENCES rider_hourly_cost(hour),
    day_of_week                    VARCHAR(15)   NOT NULL,
    month                          VARCHAR(7)    NOT NULL,
    is_weekend                     BOOLEAN       NOT NULL,
    is_night                       BOOLEAN       NOT NULL,
    is_since_launch                BOOLEAN       NOT NULL,
    order_week                     SMALLINT      NOT NULL,
    time_of_day_category           VARCHAR(30)   NOT NULL,
    net_goods_value                NUMERIC(12,2) NOT NULL,
    net_revenue                    NUMERIC(12,2) NOT NULL,
    packaging_cost                 NUMERIC(10,2) NOT NULL CHECK (packaging_cost >= 0),
    rider_cost                     NUMERIC(10,2) NOT NULL CHECK (rider_cost >= 0),
    delivery_duration              NUMERIC(6,2),
    delivery_delay_minutes         NUMERIC(6,2),
    is_on_time                     BOOLEAN,
    delivery_performance_category  VARCHAR(20)   NOT NULL,
    order_status_category          VARCHAR(20)   NOT NULL,
    customer_tenure_days           INTEGER       NOT NULL,
    customer_delivered_order_count INTEGER       NOT NULL,
    is_repeat_customer             BOOLEAN       NOT NULL,
    customer_activity_category     VARCHAR(30)   NOT NULL
);

CREATE TABLE store_night_calendar (
    store_id                  VARCHAR(20)   NOT NULL REFERENCES stores(store_id),
    city                      VARCHAR(50)   NOT NULL,
    night_enabled             BOOLEAN       NOT NULL,
    night_date                DATE          NOT NULL,
    night_delivered_orders    INTEGER       NOT NULL CHECK (night_delivered_orders >= 0),
    night_gmv                 NUMERIC(12,2) NOT NULL,
    night_discount            NUMERIC(12,2) NOT NULL,
    night_delivery_fee        NUMERIC(12,2) NOT NULL,
    night_net_revenue         NUMERIC(12,2) NOT NULL,
    night_rider_cost          NUMERIC(12,2) NOT NULL,
    night_packaging_cost      NUMERIC(12,2) NOT NULL,
    night_store_cost          NUMERIC(10,2) NOT NULL CHECK (night_store_cost >= 0),
    is_zero_order_night       BOOLEAN       NOT NULL,
    night_contribution_profit NUMERIC(12,2) NOT NULL,
    PRIMARY KEY (store_id, night_date)
);

-- Indexes for analytical queries and Power BI joins/filters
CREATE INDEX idx_orders_customer_id ON orders(customer_id);
CREATE INDEX idx_orders_store_id ON orders(store_id);
CREATE INDEX idx_orders_rider_id ON orders(rider_id);
CREATE INDEX idx_orders_order_date ON orders(order_date);
CREATE INDEX idx_orders_order_hour ON orders(order_hour);
CREATE INDEX idx_orders_city ON orders(city);
CREATE INDEX idx_orders_analysis_slice ON orders(status, is_since_launch, is_night);
CREATE INDEX idx_calendar_night_date ON store_night_calendar(night_date);

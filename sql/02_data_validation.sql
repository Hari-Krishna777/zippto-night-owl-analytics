-- ZippTo Night Owl Analytics: Post-Load PostgreSQL Validation (Day 3)

-- 1. Row counts across all 7 tables
SELECT 'customers' AS table_name, COUNT(*) AS row_count FROM customers
UNION ALL SELECT 'stores', COUNT(*) FROM stores
UNION ALL SELECT 'riders', COUNT(*) FROM riders
UNION ALL SELECT 'rider_hourly_cost', COUNT(*) FROM rider_hourly_cost
UNION ALL SELECT 'experiment_assignment', COUNT(*) FROM experiment_assignment
UNION ALL SELECT 'orders', COUNT(*) FROM orders
UNION ALL SELECT 'store_night_calendar', COUNT(*) FROM store_night_calendar;

-- 2. Primary-key uniqueness checks (expect 0 duplicate groups)
SELECT COUNT(*) AS duplicate_order_ids
FROM (SELECT order_id FROM orders GROUP BY order_id HAVING COUNT(*) > 1) t;

SELECT COUNT(*) AS duplicate_store_nights
FROM (SELECT store_id, night_date FROM store_night_calendar GROUP BY store_id, night_date HAVING COUNT(*) > 1) t;

-- 3. Referential integrity checks (expect 0 orphan records)
SELECT COUNT(*) AS orphan_customers FROM orders o LEFT JOIN customers c ON o.customer_id = c.customer_id WHERE c.customer_id IS NULL;
SELECT COUNT(*) AS orphan_stores FROM orders o LEFT JOIN stores s ON o.store_id = s.store_id WHERE s.store_id IS NULL;
SELECT COUNT(*) AS orphan_riders FROM orders o LEFT JOIN riders r ON o.rider_id = r.rider_id WHERE r.rider_id IS NULL;

-- 4. Date range & key aggregates
SELECT
    MIN(created_at_ist) AS min_ist_ts,
    MAX(created_at_ist) AS max_ist_ts,
    COUNT(*) FILTER (WHERE status = 'DELIVERED') AS delivered_orders,
    COUNT(*) FILTER (WHERE status = 'REFUNDED') AS refunded_orders,
    COUNT(*) FILTER (WHERE status = 'CANCELLED') AS cancelled_orders,
    ROUND(SUM(gmv) FILTER (WHERE status = 'DELIVERED'), 2) AS delivered_gmv,
    ROUND(SUM(net_revenue) FILTER (WHERE status = 'DELIVERED'), 2) AS delivered_net_revenue
FROM orders;

-- 5. Store-night calendar reconciliation
SELECT
    COUNT(*) AS total_store_nights,
    COUNT(*) FILTER (WHERE is_zero_order_night) AS zero_order_nights,
    SUM(night_delivered_orders) AS calendar_night_orders,
    (SELECT COUNT(*) FROM orders WHERE status = 'DELIVERED' AND is_night AND is_since_launch) AS orders_table_night_orders,
    ROUND(SUM(night_store_cost), 2) AS total_night_store_cost
FROM store_night_calendar;

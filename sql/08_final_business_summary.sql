-- ZippTo Night Owl Analytics — Module 4: Reusable Power BI Views & Executive Summary

CREATE OR REPLACE VIEW vw_night_vs_day_performance AS
WITH night_part AS (
    SELECT
        'Night (00:00-04:00)' AS day_part,
        COUNT(*) AS delivered_orders,
        ROUND(SUM(gmv), 2) AS gross_gmv,
        ROUND(AVG(gmv), 2) AS aov,
        ROUND(SUM(delivery_fee), 2) AS delivery_fee_revenue,
        ROUND(SUM(net_revenue), 2) AS net_revenue,
        ROUND(SUM(rider_cost), 2) AS rider_cost,
        ROUND(SUM(packaging_cost), 2) AS packaging_cost,
        (SELECT ROUND(SUM(night_store_cost), 2) FROM store_night_calendar) AS night_store_cost,
        ROUND(AVG(delivery_duration), 2) AS avg_delivery_mins,
        ROUND(100.0 * COUNT(*) FILTER (WHERE is_on_time) / NULLIF(COUNT(*), 0), 2) AS on_time_pct
    FROM orders
    WHERE status = 'DELIVERED' AND is_since_launch AND is_night
),
day_part AS (
    SELECT
        'Day (04:00-24:00)' AS day_part,
        COUNT(*) AS delivered_orders,
        ROUND(SUM(gmv), 2) AS gross_gmv,
        ROUND(AVG(gmv), 2) AS aov,
        ROUND(SUM(delivery_fee), 2) AS delivery_fee_revenue,
        ROUND(SUM(net_revenue), 2) AS net_revenue,
        ROUND(SUM(rider_cost), 2) AS rider_cost,
        ROUND(SUM(packaging_cost), 2) AS packaging_cost,
        0.00::NUMERIC AS night_store_cost,
        ROUND(AVG(delivery_duration), 2) AS avg_delivery_mins,
        ROUND(100.0 * COUNT(*) FILTER (WHERE is_on_time) / NULLIF(COUNT(*), 0), 2) AS on_time_pct
    FROM orders
    WHERE status = 'DELIVERED' AND is_since_launch AND NOT is_night
)
SELECT
    *,
    ROUND(net_revenue - rider_cost - packaging_cost - night_store_cost, 2) AS contribution_profit,
    ROUND((net_revenue - rider_cost - packaging_cost - night_store_cost) / NULLIF(delivered_orders, 0), 2) AS contribution_per_order
FROM (SELECT * FROM night_part UNION ALL SELECT * FROM day_part) t;

CREATE OR REPLACE VIEW vw_hourly_demand AS
SELECT
    order_hour,
    is_night,
    time_of_day_category,
    COUNT(*) AS delivered_orders,
    ROUND(SUM(gmv), 2) AS gross_gmv,
    ROUND(AVG(gmv), 2) AS aov,
    ROUND(SUM(net_revenue), 2) AS net_revenue,
    ROUND(SUM(rider_cost), 2) AS rider_cost,
    ROUND(AVG(delivery_duration), 2) AS avg_delivery_mins
FROM orders
WHERE status = 'DELIVERED' AND is_since_launch
GROUP BY order_hour, is_night, time_of_day_category
ORDER BY order_hour;

CREATE OR REPLACE VIEW vw_store_night_performance AS
SELECT
    store_id,
    city,
    COUNT(*) AS store_nights,
    COUNT(*) FILTER (WHERE is_zero_order_night) AS zero_order_nights,
    SUM(night_delivered_orders) AS total_night_orders,
    ROUND(AVG(night_delivered_orders), 2) AS avg_orders_per_night,
    ROUND(SUM(night_gmv), 2) AS total_night_gmv,
    ROUND(SUM(night_net_revenue), 2) AS total_night_net_revenue,
    ROUND(SUM(night_rider_cost), 2) AS total_night_rider_cost,
    ROUND(SUM(night_packaging_cost), 2) AS total_night_packaging_cost,
    ROUND(SUM(night_store_cost), 2) AS total_night_store_cost,
    ROUND(SUM(night_contribution_profit), 2) AS total_night_contribution_profit,
    ROUND(SUM(night_contribution_profit) / NULLIF(SUM(night_delivered_orders), 0), 2) AS contribution_per_order
FROM store_night_calendar
GROUP BY store_id, city;

CREATE OR REPLACE VIEW vw_customer_night_behavior AS
SELECT
    o.customer_id,
    c.city,
    ea.experiment_group,
    COUNT(*) AS night_delivered_orders,
    ROUND(SUM(o.gmv), 2) AS night_gmv,
    ROUND(SUM(o.net_revenue), 2) AS night_net_revenue,
    (COUNT(*) >= 2) AS is_night_repeat_customer
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
JOIN experiment_assignment ea ON o.customer_id = ea.customer_id
WHERE o.status = 'DELIVERED' AND o.is_since_launch AND o.is_night
GROUP BY o.customer_id, c.city, ea.experiment_group;

CREATE OR REPLACE VIEW vw_contribution_profitability AS
SELECT
    city,
    SUM(night_delivered_orders) AS night_orders,
    ROUND(SUM(night_net_revenue), 2) AS net_revenue,
    ROUND(SUM(night_rider_cost), 2) AS rider_cost,
    ROUND(SUM(night_packaging_cost), 2) AS packaging_cost,
    ROUND(SUM(night_store_cost), 2) AS store_cost,
    ROUND(SUM(night_contribution_profit), 2) AS contribution_profit,
    ROUND(SUM(night_contribution_profit) / NULLIF(SUM(night_delivered_orders), 0), 2) AS contribution_per_order
FROM store_night_calendar
GROUP BY city;

CREATE OR REPLACE VIEW vw_experiment_summary AS
SELECT
    ea.experiment_group,
    COUNT(DISTINCT ea.customer_id) AS assigned_users,
    COUNT(DISTINCT o.customer_id) AS active_night_users,
    COUNT(o.order_id) AS night_delivered_orders,
    ROUND(COUNT(o.order_id)::NUMERIC / COUNT(DISTINCT ea.customer_id), 4) AS night_orders_per_assigned_user,
    ROUND(COALESCE(SUM(o.gmv), 0) / COUNT(DISTINCT ea.customer_id), 2) AS night_gmv_per_assigned_user,
    ROUND(COALESCE(SUM(o.net_revenue), 0) / COUNT(DISTINCT ea.customer_id), 2) AS night_net_rev_per_assigned_user,
    ROUND(COALESCE(SUM(o.net_revenue - o.rider_cost - o.packaging_cost), 0) / COUNT(DISTINCT ea.customer_id), 2) AS night_var_contrib_per_assigned_user
FROM experiment_assignment ea
LEFT JOIN orders o
    ON ea.customer_id = o.customer_id
    AND o.status = 'DELIVERED'
    AND o.is_since_launch
    AND o.is_night
GROUP BY ea.experiment_group;

-- Quick summary check across views
SELECT * FROM vw_night_vs_day_performance;
SELECT * FROM vw_experiment_summary;

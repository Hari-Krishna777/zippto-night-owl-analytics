-- ZippTo Night Owl Analytics — Module 3C: Operational Performance Analysis (Questions 7–9)

-- ============================================================================
-- QUESTION 7: How does delivery performance differ between midnight and daytime?
-- Comparable Window: Since Launch (>= 2026-09-28 00:00 IST)
-- ============================================================================
SELECT
    CASE WHEN is_night THEN 'Night (00:00-04:00)' ELSE 'Day (04:00-24:00)' END AS day_part,
    COUNT(*) AS total_orders_all_statuses,
    COUNT(*) FILTER (WHERE status = 'DELIVERED') AS delivered_orders,
    ROUND(100.0 * COUNT(*) FILTER (WHERE status = 'CANCELLED') / NULLIF(COUNT(*), 0), 2) AS cancelled_pct,
    ROUND(AVG(delivery_duration) FILTER (WHERE status = 'DELIVERED'), 2) AS avg_delivery_mins,
    ROUND(
        (PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY delivery_duration)
         FILTER (WHERE status = 'DELIVERED'))::NUMERIC, 2
    ) AS median_delivery_mins,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE status = 'DELIVERED' AND is_on_time)
        / NULLIF(COUNT(*) FILTER (WHERE status = 'DELIVERED'), 0), 2
    ) AS on_time_pct,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE status = 'DELIVERED' AND NOT is_on_time)
        / NULLIF(COUNT(*) FILTER (WHERE status = 'DELIVERED'), 0), 2
    ) AS delayed_pct
FROM orders
WHERE is_since_launch
GROUP BY is_night
ORDER BY is_night DESC;

-- Delivery performance by hour since launch
SELECT
    order_hour,
    COUNT(*) FILTER (WHERE status = 'DELIVERED') AS delivered_orders,
    ROUND(AVG(delivery_duration) FILTER (WHERE status = 'DELIVERED'), 2) AS avg_delivery_mins,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE status = 'DELIVERED' AND is_on_time)
        / NULLIF(COUNT(*) FILTER (WHERE status = 'DELIVERED'), 0), 2
    ) AS on_time_pct
FROM orders
WHERE is_since_launch
GROUP BY order_hour
ORDER BY order_hour;

-- ============================================================================
-- QUESTION 8: How does rider cost vary by hour?
-- ============================================================================
SELECT
    rh.hour,
    CASE WHEN rh.hour IN (0, 1, 2, 3) THEN 'Night (00-04)' ELSE 'Day (04-24)' END AS day_part,
    rh.rider_cost_per_order AS configured_rider_cost,
    COUNT(o.order_id) AS delivered_orders_since_launch,
    ROUND(COALESCE(SUM(o.rider_cost), 0), 2) AS total_rider_cost_since_launch
FROM rider_hourly_cost rh
LEFT JOIN orders o
    ON rh.hour = o.order_hour
    AND o.status = 'DELIVERED'
    AND o.is_since_launch
GROUP BY rh.hour, rh.rider_cost_per_order
ORDER BY rh.hour;

-- ============================================================================
-- QUESTION 9: Which stores have the highest operating burden?
-- Uses verified store_night_calendar (includes zero-order nights)
-- ============================================================================
SELECT
    store_id,
    city,
    COUNT(*) AS total_store_nights,
    COUNT(*) FILTER (WHERE is_zero_order_night) AS zero_order_nights,
    ROUND(100.0 * COUNT(*) FILTER (WHERE is_zero_order_night) / NULLIF(COUNT(*), 0), 2) AS zero_order_night_pct,
    SUM(night_delivered_orders) AS total_night_orders,
    ROUND(AVG(night_delivered_orders), 2) AS avg_orders_per_store_night,
    ROUND(SUM(night_store_cost), 2) AS total_fixed_night_store_cost,
    ROUND(SUM(night_store_cost) / NULLIF(SUM(night_delivered_orders), 0), 2) AS fixed_store_cost_per_order
FROM store_night_calendar
GROUP BY store_id, city
ORDER BY avg_orders_per_store_night ASC, zero_order_nights DESC;

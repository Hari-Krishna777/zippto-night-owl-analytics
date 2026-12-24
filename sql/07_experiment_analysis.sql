-- ZippTo Night Owl Analytics — Module 3E: Experiment Analysis (Question 12)
-- Intention-to-Treat (ITT) analysis across ALL 42,000 assigned customers since launch (2026-09-28)

-- ============================================================================
-- QUESTION 12: What does the treatment-versus-control experiment tell us?
-- ============================================================================
-- 12A. Assignment Balance Check (All 42,000 assigned customers)
SELECT
    ea.experiment_group,
    COUNT(*) AS assigned_customers,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS group_share_pct,
    COUNT(DISTINCT c.city) AS cities_represented
FROM experiment_assignment ea
JOIN customers c ON ea.customer_id = c.customer_id
GROUP BY ea.experiment_group;

-- 12B. Intention-to-Treat (ITT) Night Order Performance Since Launch
WITH user_night_metrics AS (
    SELECT
        ea.customer_id,
        ea.experiment_group,
        COUNT(o.order_id) AS night_orders,
        COALESCE(SUM(o.gmv), 0) AS night_gmv,
        COALESCE(SUM(o.delivery_fee), 0) AS night_delivery_fee,
        COALESCE(SUM(o.net_revenue), 0) AS night_net_revenue,
        COALESCE(SUM(o.net_revenue - o.rider_cost - o.packaging_cost), 0) AS night_variable_contribution
    FROM experiment_assignment ea
    LEFT JOIN orders o
        ON ea.customer_id = o.customer_id
        AND o.status = 'DELIVERED'
        AND o.is_since_launch
        AND o.is_night
    GROUP BY ea.customer_id, ea.experiment_group
),
group_summary AS (
    SELECT
        experiment_group,
        COUNT(*) AS assigned_users,
        COUNT(*) FILTER (WHERE night_orders >= 1) AS active_night_users,
        COUNT(*) FILTER (WHERE night_orders >= 2) AS repeat_night_users,
        SUM(night_orders) AS total_night_orders,
        ROUND(AVG(night_orders), 4) AS night_orders_per_assigned_user,
        ROUND(AVG(night_gmv), 2) AS night_gmv_per_assigned_user,
        ROUND(AVG(night_net_revenue), 2) AS night_net_rev_per_assigned_user,
        ROUND(AVG(night_variable_contribution), 2) AS night_var_contrib_per_assigned_user
    FROM user_night_metrics
    GROUP BY experiment_group
)
SELECT
    *,
    ROUND(100.0 * active_night_users / NULLIF(assigned_users, 0), 2) AS night_conversion_pct,
    ROUND(100.0 * repeat_night_users / NULLIF(active_night_users, 0), 2) AS night_repeat_pct
FROM group_summary
ORDER BY experiment_group;

-- 12C. Direct Lift Calculation (free_delivery vs control)
WITH group_rates AS (
    SELECT
        ea.experiment_group,
        COUNT(DISTINCT ea.customer_id) AS assigned_users,
        COUNT(o.order_id) AS night_orders,
        COUNT(o.order_id)::NUMERIC / COUNT(DISTINCT ea.customer_id) AS orders_per_user
    FROM experiment_assignment ea
    LEFT JOIN orders o
        ON ea.customer_id = o.customer_id
        AND o.status = 'DELIVERED'
        AND o.is_since_launch
        AND o.is_night
    GROUP BY ea.experiment_group
)
SELECT
    MAX(CASE WHEN experiment_group = 'free_delivery' THEN ROUND(orders_per_user, 4) END) AS free_delivery_orders_per_user,
    MAX(CASE WHEN experiment_group = 'control' THEN ROUND(orders_per_user, 4) END) AS control_orders_per_user,
    ROUND(
        100.0 * (
            MAX(CASE WHEN experiment_group = 'free_delivery' THEN orders_per_user END)
            - MAX(CASE WHEN experiment_group = 'control' THEN orders_per_user END)
        ) / NULLIF(MAX(CASE WHEN experiment_group = 'control' THEN orders_per_user END), 0),
        2
    ) AS lift_pct
FROM group_rates;

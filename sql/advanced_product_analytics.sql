-- ============================================================
-- E-commerce Product Analytics — Advanced SQL
-- PostgreSQL-compatible analytical queries
-- Demonstrates window functions used in product analytics.
-- ============================================================

-- 1. Monthly revenue, AOV and MoM growth
WITH monthly AS (
    SELECT
        DATE_TRUNC('month', o.order_date) AS month,
        COUNT(DISTINCT o.order_id) AS orders,
        COUNT(DISTINCT o.customer_id) AS customers,
        SUM(oi.quantity * oi.price) AS revenue
    FROM orders o
    JOIN order_items oi USING (order_id)
    GROUP BY 1
)
SELECT
    month,
    orders,
    customers,
    revenue,
    revenue / NULLIF(orders, 0) AS aov,
    LAG(revenue) OVER (ORDER BY month) AS previous_month_revenue,
    revenue / NULLIF(LAG(revenue) OVER (ORDER BY month), 0) - 1 AS revenue_mom,
    SUM(revenue) OVER (
        ORDER BY month
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS cumulative_revenue
FROM monthly
ORDER BY month;


-- 2. Product ranking inside category
WITH product_sales AS (
    SELECT
        p.category,
        p.product_id,
        p.product_name,
        COUNT(DISTINCT oi.order_id) AS orders,
        SUM(oi.quantity) AS units,
        SUM(oi.quantity * oi.price) AS revenue
    FROM products p
    JOIN order_items oi USING (product_id)
    GROUP BY 1,2,3
)
SELECT
    *,
    DENSE_RANK() OVER (
        PARTITION BY category
        ORDER BY revenue DESC
    ) AS revenue_rank_in_category,
    revenue / SUM(revenue) OVER (
        PARTITION BY category
    ) AS category_revenue_share,
    PERCENT_RANK() OVER (
        PARTITION BY category
        ORDER BY revenue
    ) AS revenue_percentile
FROM product_sales
ORDER BY category, revenue_rank_in_category;


-- 3. Customer RFM inputs and value ranking
WITH customer_orders AS (
    SELECT
        o.customer_id,
        o.order_id,
        o.order_date,
        SUM(oi.quantity * oi.price) AS order_revenue
    FROM orders o
    JOIN order_items oi USING (order_id)
    GROUP BY 1,2,3
),
customer_value AS (
    SELECT
        customer_id,
        MAX(order_date) AS last_order_date,
        COUNT(DISTINCT order_id) AS frequency,
        SUM(order_revenue) AS monetary
    FROM customer_orders
    GROUP BY 1
)
SELECT
    *,
    NTILE(5) OVER (ORDER BY last_order_date) AS recency_quintile,
    NTILE(5) OVER (ORDER BY frequency) AS frequency_quintile,
    NTILE(5) OVER (ORDER BY monetary) AS monetary_quintile,
    CUME_DIST() OVER (ORDER BY monetary) AS monetary_cume_dist
FROM customer_value
ORDER BY monetary DESC;


-- 4. Cohort retention
WITH first_order AS (
    SELECT
        customer_id,
        DATE_TRUNC('month', MIN(order_date)) AS cohort_month
    FROM orders
    GROUP BY customer_id
),
activity AS (
    SELECT DISTINCT
        o.customer_id,
        f.cohort_month,
        DATE_TRUNC('month', o.order_date) AS activity_month
    FROM orders o
    JOIN first_order f USING (customer_id)
),
cohort_activity AS (
    SELECT
        customer_id,
        cohort_month,
        activity_month,
        (
            EXTRACT(YEAR FROM activity_month) * 12
            + EXTRACT(MONTH FROM activity_month)
            - EXTRACT(YEAR FROM cohort_month) * 12
            - EXTRACT(MONTH FROM cohort_month)
        )::INT AS month_number
    FROM activity
),
retention AS (
    SELECT
        cohort_month,
        month_number,
        COUNT(DISTINCT customer_id) AS active_customers
    FROM cohort_activity
    GROUP BY 1,2
)
SELECT
    cohort_month,
    month_number,
    active_customers,
    FIRST_VALUE(active_customers) OVER (
        PARTITION BY cohort_month
        ORDER BY month_number
    ) AS cohort_size,
    active_customers::DECIMAL /
        NULLIF(
            FIRST_VALUE(active_customers) OVER (
                PARTITION BY cohort_month
                ORDER BY month_number
            ), 0
        ) AS retention
FROM retention
ORDER BY cohort_month, month_number;


-- 5. Consecutive purchase gaps
WITH ordered_orders AS (
    SELECT
        customer_id,
        order_id,
        order_date,
        LAG(order_date) OVER (
            PARTITION BY customer_id
            ORDER BY order_date
        ) AS previous_order_date,
        ROW_NUMBER() OVER (
            PARTITION BY customer_id
            ORDER BY order_date
        ) AS purchase_number
    FROM orders
)
SELECT
    customer_id,
    order_id,
    purchase_number,
    order_date,
    previous_order_date,
    order_date - previous_order_date AS days_since_previous_order
FROM ordered_orders
ORDER BY customer_id, order_date;


-- 6. Pareto / cumulative product contribution
WITH product_sales AS (
    SELECT
        p.product_id,
        p.product_name,
        SUM(oi.quantity * oi.price) AS revenue
    FROM products p
    JOIN order_items oi USING (product_id)
    GROUP BY 1,2
),
ranked AS (
    SELECT
        *,
        ROW_NUMBER() OVER (ORDER BY revenue DESC) AS revenue_rank,
        SUM(revenue) OVER (
            ORDER BY revenue DESC
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS cumulative_revenue,
        SUM(revenue) OVER () AS total_revenue
    FROM product_sales
)
SELECT
    *,
    cumulative_revenue / NULLIF(total_revenue,0) AS cumulative_revenue_share
FROM ranked
ORDER BY revenue_rank;


-- 7. Reviews: compare each product rating with its category benchmark
WITH review_metrics AS (
    SELECT
        p.category,
        p.product_id,
        p.product_name,
        COUNT(r.review_id) AS reviews,
        AVG(r.rating) AS avg_rating
    FROM products p
    LEFT JOIN reviews r USING (product_id)
    GROUP BY 1,2,3
)
SELECT
    *,
    AVG(avg_rating) OVER (
        PARTITION BY category
    ) AS category_avg_rating,
    avg_rating - AVG(avg_rating) OVER (
        PARTITION BY category
    ) AS rating_vs_category,
    DENSE_RANK() OVER (
        PARTITION BY category
        ORDER BY avg_rating DESC
    ) AS rating_rank_in_category
FROM review_metrics
ORDER BY category, rating_rank_in_category;

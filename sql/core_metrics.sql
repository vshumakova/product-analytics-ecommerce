-- Core metric layer
CREATE OR REPLACE VIEW order_lines AS
SELECT
    oi.order_item_id,
    oi.order_id,
    o.customer_id,
    o.order_date,
    oi.product_id,
    p.product_name,
    p.category,
    oi.quantity,
    oi.price AS selling_price,
    oi.quantity * oi.price AS revenue
FROM order_items oi
JOIN orders o USING (order_id)
JOIN products p USING (product_id);

CREATE OR REPLACE VIEW order_metrics AS
SELECT
    order_id,
    customer_id,
    order_date,
    SUM(revenue) AS revenue,
    SUM(quantity) AS units,
    COUNT(DISTINCT product_id) AS unique_products
FROM order_lines
GROUP BY 1,2,3;

CREATE OR REPLACE VIEW customer_metrics AS
SELECT
    customer_id,
    COUNT(DISTINCT order_id) AS orders,
    SUM(revenue) AS revenue,
    MIN(order_date) AS first_order,
    MAX(order_date) AS last_order,
    AVG(revenue) AS avg_order_value
FROM order_metrics
GROUP BY 1;

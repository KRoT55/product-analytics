-- Raw CSVs → typed views. Revenue = item price + freight of delivered orders.
CREATE OR REPLACE VIEW orders AS
SELECT order_id, customer_id, order_status,
       CAST(order_purchase_timestamp AS TIMESTAMP)       AS purchased_at,
       CAST(order_approved_at AS TIMESTAMP)              AS approved_at,
       CAST(order_delivered_carrier_date AS TIMESTAMP)   AS shipped_at,
       CAST(order_delivered_customer_date AS TIMESTAMP)  AS delivered_at,
       CAST(order_estimated_delivery_date AS TIMESTAMP)  AS estimated_at
FROM read_csv_auto('{raw}/olist_orders_dataset.csv');

CREATE OR REPLACE VIEW items AS
SELECT i.order_id, i.product_id, i.seller_id, i.price, i.freight_value,
       COALESCE(t.product_category_name_english, p.product_category_name, 'unknown') AS category
FROM read_csv_auto('{raw}/olist_order_items_dataset.csv') i
LEFT JOIN read_csv_auto('{raw}/olist_products_dataset.csv') p USING (product_id)
LEFT JOIN read_csv_auto('{raw}/product_category_name_translation.csv') t USING (product_category_name);

CREATE OR REPLACE VIEW customers AS
SELECT customer_id, customer_unique_id, customer_state AS state
FROM read_csv_auto('{raw}/olist_customers_dataset.csv');

CREATE OR REPLACE VIEW reviews AS
SELECT order_id, MAX(review_score) AS review_score            -- a few orders have 2 reviews
FROM read_csv_auto('{raw}/olist_order_reviews_dataset.csv') GROUP BY order_id;

-- one row per delivered order with revenue and customer
CREATE OR REPLACE VIEW sales AS
SELECT o.order_id, o.purchased_at, date_trunc('month', o.purchased_at) AS month,
       c.customer_unique_id, c.state,
       SUM(i.price + i.freight_value) AS revenue, COUNT(*) AS n_items
FROM orders o
JOIN items i USING (order_id)
JOIN customers c USING (customer_id)
WHERE o.order_status = 'delivered'
GROUP BY ALL;

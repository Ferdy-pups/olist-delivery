-- SQLite 3.25+. Raw tables contain the columns selected in run.py.
CREATE UNIQUE INDEX orders_pk ON orders(order_id);
CREATE UNIQUE INDEX customer_pk ON customers(customer_id);
CREATE UNIQUE INDEX item_pk ON items(order_id,order_item_id);

CREATE VIEW basket AS
SELECT order_id, count(*) AS item_count, count(DISTINCT seller_id) AS sellers
FROM items GROUP BY order_id;

-- Left joins keep all orders visible for the exclusion audit.
CREATE TABLE fact AS
SELECT o.order_id, o.order_status, c.customer_unique_id AS buyer, c.customer_state AS state,
       substr(o.order_purchase_timestamp,1,7) AS month, b.item_count,b.sellers,
       CAST(julianday(date(o.order_delivered_customer_date)) -
            julianday(date(o.order_estimated_delivery_date)) AS INTEGER) AS delta_days,
       CASE
         WHEN o.order_status <> 'delivered' THEN 'other_status'
         WHEN date(o.order_delivered_customer_date) IS NULL
           OR date(o.order_estimated_delivery_date) IS NULL THEN 'missing_date'
         WHEN date(o.order_delivered_customer_date) < date(o.order_purchase_timestamp)
           OR date(o.order_estimated_delivery_date) < date(o.order_purchase_timestamp)
           THEN 'invalid_sequence'
         WHEN c.customer_state IS NULL OR c.customer_unique_id IS NULL THEN 'missing_customer'
         WHEN b.order_id IS NULL THEN 'missing_items'
         ELSE 'eligible' END AS scope
FROM orders o LEFT JOIN customers c USING(customer_id) LEFT JOIN basket b USING(order_id);
CREATE UNIQUE INDEX fact_pk ON fact(order_id);

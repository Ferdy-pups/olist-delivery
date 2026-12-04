-- One row per destination state. The rate denominator is eligible delivered orders.
SELECT state, COUNT(*) AS orders, SUM(delta_days>0) AS late_orders,
       COUNT(DISTINCT CASE WHEN delta_days>0 THEN buyer END) AS affected_buyers,
       SUM(MAX(0,delta_days)) AS days_overdue, SUM(delta_days>=7) AS late_7d,
       SUM(item_count>1) AS multi_item, SUM(sellers>1) AS multi_seller
FROM fact WHERE scope='eligible' GROUP BY state ORDER BY late_orders DESC,state;

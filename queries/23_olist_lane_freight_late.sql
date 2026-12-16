-- OBSERVED Olist. Customer-state x seller-state lane freight burden and late share, top lanes.
-- Grain: seller state -> customer state lane (delivered orders, min 200 orders).
WITH lane AS (
  SELECT s.seller_state, c.customer_state, COUNT(DISTINCT o.order_id) orders,
         SUM(i.price) gmv, SUM(i.freight_value) freight,
         AVG(o.order_delivered_customer_date > o.order_estimated_delivery_date) late_share,
         AVG(julianday(o.order_delivered_customer_date) - julianday(o.order_purchase_timestamp)) mean_delivery_days
  FROM olist_orders o
  JOIN olist_items i ON i.order_id = o.order_id
  JOIN olist_sellers s ON s.seller_id = i.seller_id
  JOIN olist_customers c ON c.customer_id = o.customer_id
  WHERE o.order_status = 'delivered'
  GROUP BY 1, 2 HAVING orders >= 200)
SELECT seller_state, customer_state, orders,
       CASE WHEN seller_state = customer_state THEN 'same_state' ELSE 'cross_state' END lane_type,
       ROUND(freight / gmv, 4) freight_to_gmv, ROUND(late_share, 4) late_share,
       ROUND(mean_delivery_days, 2) mean_delivery_days,
       RANK() OVER (ORDER BY orders DESC) lane_rank,
       ROUND(1.0 * orders / SUM(orders) OVER (), 4) order_share
FROM lane ORDER BY lane_rank LIMIT 30;

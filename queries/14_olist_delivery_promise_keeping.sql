-- OBSERVED (Olist). Late delivery rate by customer state, promise vs actual. Grain: state.
SELECT c.customer_state, COUNT(*) delivered_orders,
       AVG(julianday(o.order_delivered_customer_date)-julianday(o.order_purchase_timestamp)) avg_delivery_days,
       AVG(CASE WHEN o.order_delivered_customer_date>o.order_estimated_delivery_date THEN 1.0 ELSE 0 END) late_rate
FROM olist_orders o JOIN olist_customers c ON c.customer_id=o.customer_id
WHERE o.order_status='delivered' AND o.order_delivered_customer_date IS NOT NULL
GROUP BY c.customer_state HAVING COUNT(*)>=1000 ORDER BY late_rate DESC;

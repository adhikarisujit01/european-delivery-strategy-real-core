-- OBSERVED Olist. Fulfillment funnel stage durations and shipping-limit SLA breach by month.
-- Grain: purchase month. Durations in days from observed timestamps.
WITH o AS (
  SELECT strftime('%Y-%m', order_purchase_timestamp) ym,
         julianday(order_approved_at) - julianday(order_purchase_timestamp) approve_d,
         julianday(order_delivered_carrier_date) - julianday(order_approved_at) carrier_d,
         julianday(order_delivered_customer_date) - julianday(order_delivered_carrier_date) transit_d,
         julianday(order_delivered_customer_date) - julianday(order_estimated_delivery_date) late_d
  FROM olist_orders WHERE order_status = 'delivered'),
sla AS (
  SELECT strftime('%Y-%m', oo.order_purchase_timestamp) ym,
         AVG(i.shipping_limit_date < oo.order_delivered_carrier_date) breach_rate
  FROM olist_orders oo JOIN olist_items i ON i.order_id = oo.order_id
  WHERE oo.order_status = 'delivered' GROUP BY 1)
SELECT o.ym purchase_month, COUNT(*) delivered_orders,
       ROUND(AVG(approve_d), 2) mean_approve_days, ROUND(AVG(carrier_d), 2) mean_carrier_handover_days,
       ROUND(AVG(transit_d), 2) mean_transit_days, ROUND(AVG(late_d > 0), 4) late_share,
       ROUND(AVG(CASE WHEN late_d > 0 THEN late_d END), 2) mean_days_late_when_late,
       ROUND(s.breach_rate, 4) shipping_limit_breach_rate
FROM o JOIN sla s ON s.ym = o.ym GROUP BY o.ym ORDER BY o.ym;

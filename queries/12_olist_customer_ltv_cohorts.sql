-- OBSERVED (Olist real marketplace). Monthly cohort cumulative revenue per customer. Grain: cohort month x offset.
WITH cust AS (
  SELECT c.customer_unique_id, o.order_id, o.order_purchase_timestamp,
         MIN(o.order_purchase_timestamp) OVER (PARTITION BY c.customer_unique_id) first_ts
  FROM olist_orders o JOIN olist_customers c ON c.customer_id=o.customer_id
  WHERE o.order_status='delivered'),
rev AS (SELECT i.order_id, SUM(i.price+i.freight_value) revenue FROM olist_items i GROUP BY i.order_id),
joined AS (
  SELECT strftime('%Y-%m', first_ts) cohort_month,
         CAST((julianday(order_purchase_timestamp)-julianday(first_ts))/30.44 AS INT) month_offset,
         customer_unique_id, r.revenue
  FROM cust JOIN rev r ON r.order_id=cust.order_id),
sizes AS (SELECT cohort_month, COUNT(DISTINCT customer_unique_id) cohort_customers FROM joined GROUP BY 1)
SELECT j.cohort_month, j.month_offset, s.cohort_customers,
       SUM(j.revenue)/s.cohort_customers revenue_per_cohort_customer,
       SUM(SUM(j.revenue)) OVER (PARTITION BY j.cohort_month ORDER BY j.month_offset)/s.cohort_customers cumulative_ltv_proxy
FROM joined j JOIN sizes s ON s.cohort_month=j.cohort_month
WHERE j.cohort_month BETWEEN '2017-01' AND '2018-06' AND j.month_offset<=12
GROUP BY j.cohort_month, j.month_offset ORDER BY 1,2;

-- OBSERVED. Repeat vendor vs exploration per order sequence. Grain: order sequence number.
WITH seq AS (
  SELECT user_id, vendor_id, order_date,
         ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY order_timestamp) seq_no,
         ROW_NUMBER() OVER (PARTITION BY user_id, vendor_id ORDER BY order_timestamp) vendor_seq
  FROM fact_takeout_order)
SELECT seq_no, COUNT(*) orders,
       AVG(CASE WHEN vendor_seq>1 THEN 1.0 ELSE 0 END) repeat_vendor_rate
FROM seq WHERE seq_no<=20 GROUP BY seq_no ORDER BY seq_no;

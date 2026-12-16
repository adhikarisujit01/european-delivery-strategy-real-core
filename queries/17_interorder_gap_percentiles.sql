-- OBSERVED. Inter-order gap distribution per user via LAG over order sequence, percentile bands
-- via NTILE. Conditional on repeat-user sample (min 2 orders/user). Grain: gap percentile band.
WITH seq AS (
  SELECT user_id, order_date,
         LAG(order_date) OVER (PARTITION BY user_id ORDER BY order_date, order_id) prev_date
  FROM fact_takeout_order),
gaps AS (
  SELECT user_id, julianday(order_date) - julianday(prev_date) gap_days
  FROM seq WHERE prev_date IS NOT NULL),
banded AS (SELECT *, NTILE(10) OVER (ORDER BY gap_days) decile FROM gaps)
SELECT decile, COUNT(*) gaps, ROUND(MIN(gap_days), 2) min_gap_days,
       ROUND(AVG(gap_days), 2) mean_gap_days, ROUND(MAX(gap_days), 2) max_gap_days,
       ROUND(100.0 * SUM(gap_days <= 1) / COUNT(*), 1) pct_within_1d
FROM banded GROUP BY decile ORDER BY decile;

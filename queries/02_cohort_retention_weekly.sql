-- OBSERVED. Weekly first-order cohort retention. Grain: cohort week x weeks since first order.
-- Left-truncation caveat: first observed order is not necessarily first ever order (3-week window).
WITH firsts AS (SELECT user_id, MIN(order_date) first_date FROM fact_takeout_order GROUP BY user_id),
cohort AS (SELECT user_id, CAST(strftime('%W',first_date) AS INT) cohort_week, first_date FROM firsts),
activity AS (
  SELECT c.cohort_week,
         CAST((julianday(o.order_date)-julianday(c.first_date))/7 AS INT) week_offset,
         COUNT(DISTINCT o.user_id) active_users
  FROM fact_takeout_order o JOIN cohort c ON c.user_id=o.user_id GROUP BY 1,2),
sizes AS (SELECT cohort_week, COUNT(*) cohort_users FROM cohort GROUP BY 1)
SELECT a.cohort_week, a.week_offset, s.cohort_users, a.active_users,
       1.0*a.active_users/s.cohort_users retention_rate
FROM activity a JOIN sizes s ON s.cohort_week=a.cohort_week ORDER BY 1,2;

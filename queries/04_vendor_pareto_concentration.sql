-- OBSERVED. Vendor Pareto: cumulative order share by vendor rank. Grain: vendor.
WITH v AS (SELECT vendor_id, COUNT(*) orders, COUNT(DISTINCT user_id) buyers FROM fact_takeout_order GROUP BY vendor_id),
r AS (SELECT *, ROW_NUMBER() OVER (ORDER BY orders DESC) rn,
             SUM(orders) OVER () total_orders,
             SUM(orders) OVER (ORDER BY orders DESC ROWS UNBOUNDED PRECEDING) cum_orders,
             COUNT(*) OVER () total_vendors FROM v)
SELECT rn, vendor_id, orders, buyers, 1.0*cum_orders/total_orders cum_order_share,
       1.0*rn/total_vendors vendor_share
FROM r WHERE rn<=50 OR rn IN (100,200,500,1000,2000,3000) ORDER BY rn;

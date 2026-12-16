-- OBSERVED inputs, DERIVED composite score. District expansion attractiveness. Grain: district.
-- Score = mean PERCENT_RANK of demand density, repeat rate, price proxy, vendor diversity, low concentration.
WITH d AS (
  SELECT district_id, COUNT(*) orders, COUNT(DISTINCT user_id) buyers, COUNT(DISTINCT vendor_id) vendors,
         AVG(price_mid_cny) avg_price_proxy,
         1.0*COUNT(*)/COUNT(DISTINCT user_id) orders_per_buyer
  FROM fact_takeout_order GROUP BY district_id),
share AS (SELECT district_id, 1.0*COUNT(*)/SUM(COUNT(*)) OVER (PARTITION BY district_id) s
          FROM fact_takeout_order GROUP BY district_id, vendor_id),
hhi AS (SELECT district_id, SUM(s*s) hhi FROM share GROUP BY district_id),
scored AS (
  SELECT d.*, h.hhi,
    PERCENT_RANK() OVER (ORDER BY d.orders) r_demand,
    PERCENT_RANK() OVER (ORDER BY d.orders_per_buyer) r_repeat,
    PERCENT_RANK() OVER (ORDER BY d.avg_price_proxy) r_price,
    PERCENT_RANK() OVER (ORDER BY d.vendors) r_supply,
    PERCENT_RANK() OVER (ORDER BY h.hhi DESC) r_competition_headroom
  FROM d JOIN hhi h ON h.district_id=d.district_id)
SELECT *, (r_demand+r_repeat+r_price+r_supply+r_competition_headroom)/5.0 expansion_score,
       RANK() OVER (ORDER BY (r_demand+r_repeat+r_price+r_supply+r_competition_headroom)/5.0 DESC) expansion_rank
FROM scored ORDER BY expansion_rank;

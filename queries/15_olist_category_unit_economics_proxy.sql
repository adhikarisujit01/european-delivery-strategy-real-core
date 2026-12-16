-- OBSERVED price/freight (Olist), DERIVED freight burden. Category economics proxy. Grain: category.
SELECT COALESCE(t.product_category_name_english, p.product_category_name) category,
       COUNT(DISTINCT i.order_id) orders, AVG(i.price) avg_price_brl, AVG(i.freight_value) avg_freight_brl,
       SUM(i.freight_value)/SUM(i.price) freight_to_price,
       PERCENT_RANK() OVER (ORDER BY SUM(i.freight_value)/SUM(i.price)) freight_burden_pct_rank
FROM olist_items i JOIN olist_products p ON p.product_id=i.product_id
LEFT JOIN category_translation t ON t.product_category_name=p.product_category_name
GROUP BY category HAVING orders>=1000 ORDER BY freight_to_price DESC LIMIT 25;

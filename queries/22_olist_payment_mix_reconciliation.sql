-- OBSERVED Olist payments (first use of olist_payments). Payment mix, installments, and
-- reconciliation of payment_value vs item price+freight. Grain: payment type.
WITH order_totals AS (
  SELECT order_id, SUM(price + freight_value) item_total FROM olist_items GROUP BY 1),
pay AS (
  SELECT order_id, SUM(payment_value) paid_total FROM olist_payments GROUP BY 1),
recon AS (
  SELECT o.order_id, ABS(p.paid_total - t.item_total) diff
  FROM olist_orders o JOIN order_totals t ON t.order_id = o.order_id
  JOIN pay p ON p.order_id = o.order_id)
SELECT p.payment_type, COUNT(*) payment_rows, COUNT(DISTINCT p.order_id) orders,
       ROUND(SUM(p.payment_value), 0) paid_brl,
       ROUND(1.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 4) row_share,
       ROUND(AVG(p.payment_installments), 2) mean_installments,
       ROUND(AVG(p.payment_value), 2) mean_payment_brl,
       (SELECT COUNT(*) FROM recon WHERE diff > 1.0) orders_recon_diff_gt_1brl,
       (SELECT ROUND(AVG(diff), 4) FROM recon) mean_abs_recon_diff_brl
FROM olist_payments p GROUP BY p.payment_type ORDER BY paid_brl DESC;

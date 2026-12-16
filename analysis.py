"""Statistics on real cores + modeled European unit-economics layer.
Observed/derived/modeled labels are carried into results/summary.json.
"""
import json, os, sqlite3
import numpy as np
import pandas as pd

ROOT = os.path.dirname(__file__)
rng = np.random.default_rng(20261215)

def bootstrap_ci(values, stat=np.mean, n=2000):
    values = np.asarray(values, dtype=float)
    boots = np.empty(n)
    for i in range(n):
        boots[i] = stat(values[rng.integers(0, len(values), size=len(values))])
    return float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))

def ols(y, X, names):
    X1 = np.column_stack([np.ones(len(y)), X])
    beta, *_ = np.linalg.lstsq(X1, y, rcond=None)
    resid = y - X1 @ beta
    dof = len(y) - X1.shape[1]
    sigma2 = (resid @ resid) / dof
    XtX_inv = np.linalg.inv(X1.T @ X1)
    cov = sigma2 * XtX_inv
    se = np.sqrt(np.diag(cov))
    # HC3 heteroskedasticity-robust SEs
    h = np.einsum("ij,jk,ik->i", X1, XtX_inv, X1)
    meat = X1.T @ np.diag((resid / (1 - h)) ** 2) @ X1
    cov_hc3 = XtX_inv @ meat @ XtX_inv
    se_hc3 = np.sqrt(np.diag(cov_hc3))
    # VIF per regressor
    vif = {}
    for j, nm in enumerate(names):
        others = np.delete(X, j, axis=1)
        Xo = np.column_stack([np.ones(len(y)), others])
        b, *_ = np.linalg.lstsq(Xo, X[:, j], rcond=None)
        r = X[:, j] - Xo @ b
        r2j = 1 - (r @ r) / ((X[:, j] - X[:, j].mean()) ** 2).sum()
        vif[nm] = float(1 / max(1 - r2j, 1e-9))
    ss_tot = ((y - y.mean()) ** 2).sum()
    r2 = 1 - (resid @ resid) / ss_tot
    return {"n": int(len(y)), "r2": float(r2),
            "vif": vif,
            "coefficients": {n: {"coef": float(b), "se": float(s), "se_hc3": float(sh),
                                 "ci95_hc3": [float(b-1.96*sh), float(b+1.96*sh)]}
                             for n, b, s, sh in zip(["intercept"]+names, beta, se, se_hc3)}}

def main():
    con = sqlite3.connect(os.path.join(ROOT, "warehouse.db"))
    out = {}
    # ---- OBSERVED headline (TRD) ----
    q = lambda s: con.execute(s).fetchone()
    out["observed_trd"] = {
        "orders": q("SELECT COUNT(*) FROM fact_takeout_order")[0],
        "users": q("SELECT COUNT(DISTINCT user_id) FROM fact_takeout_order")[0],
        "active_vendors": q("SELECT COUNT(DISTINCT vendor_id) FROM fact_takeout_order")[0],
        "catalog_vendors": q("SELECT COUNT(*) FROM dim_vendor")[0],
        "districts": q("SELECT COUNT(DISTINCT district_id) FROM fact_takeout_order")[0],
        "date_min": q("SELECT MIN(order_date) FROM fact_takeout_order")[0],
        "date_max": q("SELECT MAX(order_date) FROM fact_takeout_order")[0],
        "repeat_user_rate": q("SELECT AVG(c>1) FROM (SELECT COUNT(*) c FROM fact_takeout_order GROUP BY user_id)")[0],
        "orders_per_user": q("SELECT 1.0*COUNT(*)/COUNT(DISTINCT user_id) FROM fact_takeout_order")[0],
    }
    per_user = pd.read_sql("SELECT user_id, COUNT(*) orders, SUM(price_mid_cny) spend FROM fact_takeout_order GROUP BY user_id", con)
    # NOTE: repeat rate is 100% by sample construction; a bootstrap CI would be degenerate [1,1]
    # and is deliberately not reported. Population correction scenarios live in robustness.py.
    out["sampling_caveat"] = "TRD train sample contains minimum 2 orders per user (repeat-user sample); repeat rate is 100% by construction and must not be quoted as population retention. Cohort/KM results are conditional on this sampled repeat population."
    lo, hi = bootstrap_ci(per_user.spend.values)
    out["bootstrap_spend_proxy_per_user_ci95_cny"] = [lo, hi]
    out["spend_proxy_per_user_mean_cny"] = float(per_user.spend.mean())
    # ---- Repeat timing: conditional gap distribution (hours) + censored time-to-third-order ----
    # Sample requires >=2 orders/user, so time-to-second-order is fully observed (no censoring):
    # report the empirical gap distribution from timestamps, not a dressed-up KM curve.
    seq = pd.read_sql("SELECT user_id, order_timestamp FROM fact_takeout_order ORDER BY user_id, order_timestamp", con)
    seq["rn"] = seq.groupby("user_id").cumcount() + 1
    piv = seq[seq.rn <= 3].pivot(index="user_id", columns="rn", values="order_timestamp")
    gap2_h = (piv[2] - piv[1]) / 3600.0
    out["gap_to_second_order_hours_conditional"] = {
        "label": "OBSERVED conditional on repeat-user sample; fully observed, no censoring",
        "median": float(gap2_h.median()), "p25": float(gap2_h.quantile(.25)),
        "p75": float(gap2_h.quantile(.75)), "share_same_day": float((gap2_h < 24).mean()),
        "share_within_7d": float((gap2_h < 24 * 7).mean())}
    # Time-to-third-order IS right-censored at window end for users with exactly 2 orders.
    window_end_ts = int(seq.order_timestamp.max())
    has3 = piv[3].notna() if 3 in piv else pd.Series(False, index=piv.index)
    days3 = np.where(has3, (piv[3] - piv[1]) / 86400.0, (window_end_ts - piv[1]) / 86400.0)
    km, surv = [], 1.0
    ev_days = np.sort(np.unique(np.floor(days3[has3.values])))
    for d in ev_days:
        at_risk = int((days3 >= d).sum()); events = int(((np.floor(days3) == d) & has3.values).sum())
        if at_risk > 0:
            surv *= (1 - events / at_risk)
        km.append({"day": int(d), "survival_no_third_order": float(surv), "at_risk": at_risk})
    out["km_time_to_third_order"] = km
    out["censoring_note"] = ("Time-to-second-order is fully observed in this repeat-user sample and "
                             "reported as an empirical gap distribution. Time-to-third-order is "
                             "right-censored at the 3-week window end; KM handles that censoring. "
                             "Left truncation: first observed != first ever.")

    # ---- Regression (observed association, not causal): vendor demand vs quality/supply ----
    vend = pd.read_sql("""
        SELECT o.vendor_id, COUNT(*) orders, AVG(o.price_mid_cny) avg_price, d.poi_score,
               d.delivery_comment_avg_score delivery_score, d.food_comment_avg_score food_score
        FROM fact_takeout_order o JOIN dim_vendor d ON d.vendor_id=o.vendor_id
        GROUP BY o.vendor_id HAVING orders>=20""", con).dropna()
    # poi_score=0 is a missing-data sentinel, not a quality score; poi/food scores are near-duplicates.
    vend_clean = vend[vend.poi_score > 0].copy()
    out["regression_log_vendor_orders"] = ols(
        np.log(vend_clean.orders.values),
        vend_clean[["poi_score","delivery_score","food_score","avg_price"]].values,
        ["poi_score","delivery_score","food_score","avg_price_proxy_cny"])
    out["regression_sentinel_audit"] = {
        "vendors_ge20_orders": int(len(vend)),
        "zero_score_vendors_dropped": int((vend.poi_score == 0).sum()),
        "corr_poi_food": float(vend_clean.poi_score.corr(vend_clean.food_score)),
        "note": "Zero poi_score is a missing sentinel. poi/food near-duplicate (VIF reported); "
                "interpret score coefficients jointly, not individually."}
    out["regression_note"] = ("Association only, HC3 robust SEs. Scores may reflect demand "
                              "(reverse causality); no causal claim.")
    # ---- OBSERVED headline (Olist) ----
    out["observed_olist"] = {
        "orders": q("SELECT COUNT(*) FROM olist_orders")[0],
        "delivered": q("SELECT COUNT(*) FROM olist_orders WHERE order_status='delivered'")[0],
        "items": q("SELECT COUNT(*) FROM olist_items")[0],
        "sellers": q("SELECT COUNT(*) FROM olist_sellers")[0],
        "gmv_brl": q("SELECT SUM(price) FROM olist_items")[0],
        "freight_brl": q("SELECT SUM(freight_value) FROM olist_items")[0],
        "freight_to_gmv": q("SELECT SUM(freight_value)/SUM(price) FROM olist_items")[0],
        "repeat_customer_rate": q("""SELECT AVG(c>1) FROM (SELECT COUNT(*) c FROM olist_orders o
            JOIN olist_customers cu ON cu.customer_id=o.customer_id GROUP BY cu.customer_unique_id)""")[0],
    }
    # ---- MODELED European unit economics (assumptions, not observed) ----
    # Anchor AOV to a European delivery basket assumption range; TRD/Olist do not observe EU fees/costs.
    N = 20000
    aov = rng.triangular(18, 25, 34, N)              # EUR basket, modeled
    take = rng.triangular(0.18, 0.25, 0.32, N)       # commission take rate, modeled
    delivery_fee = rng.triangular(0.0, 1.49, 2.99, N)
    service_fee = rng.triangular(0.49, 0.99, 1.99, N)
    courier = rng.triangular(3.5, 5.0, 7.5, N)       # EUR per order, modeled
    promo = rng.triangular(0.0, 0.8, 2.5, N)         # promo cost per order, modeled
    payment_support = rng.triangular(0.4, 0.7, 1.2, N)
    contribution = aov*take + delivery_fee + service_fee - courier - promo - payment_support
    out["modeled_eu_contribution_per_order_eur"] = {
        "label": "MODELED - assumptions, not observed in any source dataset",
        "mean": float(contribution.mean()), "median": float(np.median(contribution)),
        "p5": float(np.percentile(contribution,5)), "p95": float(np.percentile(contribution,95)),
        "prob_positive": float((contribution>0).mean()),
        "expected_shortfall_5pct": float(contribution[contribution<=np.percentile(contribution,5)].mean()),
        "assumptions": {"aov_triangular_eur":[18,25,34],"take_rate":[0.18,0.25,0.32],
                        "delivery_fee_eur":[0,1.49,2.99],"service_fee_eur":[0.49,0.99,1.99],
                        "courier_cost_eur":[3.5,5.0,7.5],"promo_per_order_eur":[0,0.8,2.5],
                        "payment_support_eur":[0.4,0.7,1.2], "draws": N},
    }
    # Break-even courier cost at median assumptions
    out["modeled_breakeven"] = {
        "courier_cost_eur_at_median_assumptions": float(25*0.25+1.49+0.99-0.8-0.7),
        "take_rate_at_median_assumptions": float((5.0+0.8+0.7-1.49-0.99)/25),
        "label": "MODELED",
    }
    # CAC/LTV modeled: LTV = contribution x expected orders (repeat anchored to observed TRD orders/user, scaled)
    exp_orders_12m = rng.triangular(6, 14, 30, N)   # modeled, informed by observed repeat intensity
    cac = rng.triangular(8, 18, 40, N)              # EUR, modeled
    ltv = np.maximum(contribution, -2) * exp_orders_12m
    out["modeled_ltv_cac"] = {"label":"MODELED","ltv_median_eur":float(np.median(ltv)),
        "cac_median_eur":float(np.median(cac)),"prob_ltv_gt_cac":float((ltv>cac).mean()),
        "ltv_cac_median_ratio": float(np.median(ltv/np.maximum(cac,1)))}
    # ---- DiD pilot design power (prospective, modeled) ----
    # Two-arm cluster design, standardized effect d, alpha .05, power .8, ICC .02, cluster size 500 orders
    from math import ceil
    z = 1.96 + 0.84
    for d in [0.2, 0.35, 0.5]:
        n_ind = 2 * z**2 / d**2
        deff = 1 + (500-1)*0.02
        out.setdefault("did_pilot_power", {})[f"effect_{d}sd"] = {
            "clusters_per_arm": int(ceil(n_ind*deff/500)), "design_effect": deff,
            "note": "geohash/district clusters, ICC=0.02 assumed, 500 orders/cluster"}
    # Empirical ICC of daily order counts across aoi micro-markets (for pilot cluster design)
    aoi = pd.read_sql("SELECT aoi_id, date(order_date) d, COUNT(*) n FROM fact_takeout_order "
                      "WHERE aoi_id IS NOT NULL GROUP BY 1,2", con)
    grand = aoi.n.mean(); groups = aoi.groupby("aoi_id").n
    msb = float((groups.size() * (groups.mean() - grand) ** 2).sum() / max(groups.ngroups - 1, 1))
    msw = float(groups.apply(lambda x: ((x - x.mean()) ** 2).sum()).sum() / max(len(aoi) - groups.ngroups, 1))
    k0 = float(groups.size().mean())
    icc = max((msb - msw) / (msb + (k0 - 1) * msw), 0.0) if msb + (k0 - 1) * msw > 0 else 0.0
    out["empirical_aoi_icc"] = {"aoi_clusters": int(groups.ngroups), "mean_orders_per_aoi_day": float(grand),
                                "icc_daily_counts": float(icc),
                                "label": "DERIVED size-heterogeneity ICC of aoi daily counts (0.90 reflects hugely "
                                         "unequal aoi sizes, NOT the outcome ICC for DiD power). Pilot "
                                         "outcome ICC must be estimated on European contribution/repeat data; "
                                         "power grid in robustness.py spans ICC 0.01-0.05."}
    os.makedirs(os.path.join(ROOT,"results"), exist_ok=True)
    with open(os.path.join(ROOT,"results","summary.json"),"w") as f:
        json.dump(out, f, indent=2, default=str)
    print(json.dumps({k:v for k,v in out.items() if k!="km_time_to_third_order"}, indent=2, default=str)[:4000])

if __name__ == "__main__":
    main()

# Interview Defense — 25 Questions

Rule: observed, derived, modeled. Say which one every number is. Never claim Stockholm findings,
observed EU profit, promo causality, or population retention.

1. **What data is real?** TRD 1,068,495 Meituan takeout orders (CC BY) and Olist 99,441 marketplace
   orders with price/freight/payment (CC BY-NC-SA). EU fees/costs are modeled. Stockholm DHRD is
   pipeline-ready, Drive access restricted, no findings claimed.
2. **Why Beijing/Brazil for a European role?** No accessible official European order-level dataset
   with commercial fields exists today; DHRD Stockholm is the target and access is documented as blocked.
   Method transfers: cohorts, concentration, expansion scoring, guardrails. Magnitudes do not transfer.
3. **Repeat rate?** 100% by construction, minimum 2 orders/user. Conditional retention only:
   first cohort 71% active week 1, 56% week 2. Quoting population retention would be dishonest.
4. **Cohort grain?** User, first observed order week, offset weeks. Left truncation: first observed
   is not first ever. Time-to-second-order fully observed: median gap 47.8h, 33.6% same-day. Time-to-third-order is right-censored; KM handles that.
5. **Price proxy?** TRD gives price intervals; midpoints 22/32.5/42.5/57/80 CNY. Levels move with
   midpoint choice; order-share and ranking conclusions are robust, spend levels are proxy.
6. **HHI interpretation?** Sum of squared vendor order shares per district, 0.0018–0.0054.
   Effective vendors 185–563. Supply fragmented; no exclusive-supply moat.
7. **Expansion score weights?** Equal-weight mean PERCENT_RANK of demand, orders/buyer, price proxy,
   vendor supply, low concentration. Transparent and challengeable; sensitivity: reweight and check rank stability.
8. **Why district 0 first?** Largest demand (241k orders), high repeat intensity, most vendors, lowest HHI.
   Score 0.90. District 6 second on repeat intensity.
9. **Regression claim?** Log vendor orders on scores and price proxy, zero-score sentinel vendors
   dropped, n=2,484, R2 about 0.07, HC3 robust SEs, poi/food VIF about 13 (near-duplicates).
   Association only; scores may reflect demand. Only price coefficient is clearly nonzero. No causal claim.
10. **Bootstrap CI meaning?** Resampling users; spend proxy per user CI about CNY 218–220.
    Precision of sample mean, not population or Europe transfer uncertainty.
11. **Monte Carlo inputs?** Triangular ranges in Excel. Median EUR 1.87, P(positive) 87% independent,
    92% correlated copula (assumption effect), combined downside median EUR -0.54. Labeled modeled.
    Eurostat employee labour cost challenges courier assumptions in NL/DE/SE.
12. **Break-evens?** Courier EUR 7.23 and take rate 16.1% at median assumptions. Formula in live Excel scenario.
13. **LTV/CAC?** Modeled: median LTV EUR 28, CAC EUR 21, P(LTV>CAC) about 60%. Expected orders and CAC assumed.
14. **What would change recommendation?** Courier cost above break-even, promo share rising without repeat lift,
    district repeat falling, vendor churn, or Stockholm data contradicting district scoring logic.
15. **DiD pilot?** Geohash/aoi clusters, pre-period, pre-trend placebo, CUPED, guardrails, stop rule.
    0.2 SD needs 5/9/21 clusters/arm at ICC 0.01/0.02/0.05; minimum 8/arm for cluster-robust inference.
16. **Olist freight lesson?** Freight 16.6% of GMV, category-varying. Delivery charge discipline is category-specific;
    freight is observed charge, not courier cost.
17. **Olist repeat 3.1% vs TRD repeat?** Different sampling and category purchase frequency. Contrast proves
    sampling/definition discipline matters more than headline repeat.
18. **SQL toughest query?** 25 queries: cohort retention, expansion PERCENT_RANK, recursive calendar
    gap-fill, LAG inter-order gaps, vendor rank mobility, aoi HHI, Olist funnel/payment/lane/freight physics.
19. **Window functions used?** LAG WoW, rolling 7d frame, ROW_NUMBER sequence, NTILE/PERCENT_RANK,
    cumulative SUM frames, RANK. Explain frame choices.
20. **Data quality checks?** Row counts vs source, hashes in manifest, verify.py query non-empty,
    warehouse counts, orphan logic via joins, delivered-status filters stated.
21. **License compliance?** Code MIT; TRD CC BY attribution; Olist CC BY-NC-SA non-commercial share-alike,
    raw data not redistributed, download script only.
22. **What real Uber data replaces assumptions?** Order contribution, courier cost/time, promo exposure,
    CAC channel, vendor commission, delivery fee, refunds, geohash demand/supply, experiment history.
23. **Promo causality?** Not identifiable in source data. Need randomized holdout or DiD with pre-trends.
    Elasticity proxy would be labeled non-causal.
24. **Where to Play / How to Win answer?** Play top-ranked dense districts first; win on discovery,
    reliability, repeat, promo discipline, tranche guardrails. Kill criteria before scale.
25. **Biggest weakness?** Geography transfer and modeled EU economics. Mitigation is honest labeling,
    uncertainty quantification, pilot design, and Stockholm rerun when access returns.

## Two-minute talk track
"I built a real-orders strategy case. One million real takeout orders and one hundred thousand real
marketplace orders with money fields. Observed demand, cohorts, and vendor concentration say supply is
fragmented and expansion should concentrate in dense, repeat-strong districts with tranche guardrails.
European profitability is modeled because fees, courier costs, promos, and CAC are not in public data;
Monte Carlo says median contribution is positive but downside is real, so pilot with DiD before scale.
Stockholm Delivery Hero data is the European core I targeted; access is currently restricted upstream,
pipeline is ready, and I claim no Stockholm findings until I analyze it."

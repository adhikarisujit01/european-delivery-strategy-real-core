# Transferability Validation — Beijing/Brazil Evidence to a European Decision

Question: what from the real cores may a European strategy decision legitimately use,
and what must be re-estimated in Europe before money moves? Numbers below are from
`results/summary.json`, `results/robustness.json`, `results/europe_calibration.csv`.

## Transfers (method and qualitative structure)
- **Cohort/gap discipline.** Median gap to second order 47.8 hours, 33.6% same-day,
  83.0% within 7 days (observed, conditional on repeat-user sample). The *shape* —
  repeat decided in days, not months — is the transferable planning prior; the level is not.
- **Supply fragmentation.** District vendor HHI 0.0018–0.0054, aoi micro-market HHI similar
  order (query 25). No exclusive-supply moat in observed data; European implication is to
  test, not assume, vendor exclusivity before paying for it.
- **Ranking method with uncertainty.** District expansion score with user-cluster bootstrap
  (B=200): district 0 rank 1 with probability 1.00, district 6 rank 2, district 9 top-3
  probability 0.97. Concentrate where rank is stable; that decision rule transfers even
  though Beijing district identities do not.
- **Freight/category discipline (Olist).** Freight/GMV 16.6% overall, state burden 0.83x–
  national and rising cross-state (queries 19, 23), weight-decile freight physics (query 24).
  Delivery-cost discipline is lane- and category-specific everywhere; magnitudes are Brazilian.
- **Guardrail architecture.** Tranche release, contribution/repeat/vendor-churn floors,
  two-week stop rule, cluster DiD pilot. Pure decision design; fully transferable.

## Does not transfer (magnitudes that must be re-estimated in Europe)
- **Repeat/retention levels.** Repeat-user sample (min 2 orders/user); population scenarios
  at 30/50/70% single-order share give 4.04/3.17/2.30 orders per user per 3 weeks versus
  5.34 conditional. European repeat and CAC are pilot outputs, not imports.
- **Spend levels.** Price-band midpoint proxy: mean order value CNY 41.07 base,
  -23% to +19% across plausible midpoint vectors. No European AOV claim comes from TRD.
- **Window tail.** 3-week window; KM median days-to-third-order stable across 7/14/21-day
  truncation, but repeat beyond 3 weeks is unobserved. No LTV tail is extrapolated.
- **District attribution.** Order district vs vendor district differ for a large share of
  orders (vendors sell across districts); district supply counts are demand-side geography,
  not vendor location. European scoring must define geography by delivery address/geohash.

## European calibration that bounds (and challenges) the modeled layer
Observed Eurostat country statistics (`europe_calibration.py`, free reuse with attribution):
monthly minimum wage NL EUR 2,295 / DE 2,343 / ES 1,425 / PL 1,139 (SE/IT no statutory
minimum); hourly transport labour cost NL EUR 41.0 (2024) / DE 35.8 / SE 38.3 / IT 28.3 /
ES 26.3 / PL 17.9; population density NL 529.5/km2 vs SE 26.0; GDP per capita SE/NL about
EUR 44-45k vs PL 15.4k. Food-delivery penetration 2024 (share of individuals buying
restaurant delivery online, previous 3 months): NL 46.0%, ES 24.9%, DE 23.8%, SE 21.8%,
PL 10.6%, IT 7.5%. Netherlands is a mature, dense, high-penetration market: education CAC
should be lower, competitive promo intensity higher. Italy/Poland are earlier-stage:
trial subsidy and supply building matter more, contribution guardrails bind later.

**Hard implication:** full employee labour cost implies roughly EUR 6–20 labour cost per
delivery at 2–3 deliveries/hour, above modeled break-even courier cost EUR 7.23 in
NL/DE/SE. Modeled median contribution EUR 1.87/order therefore holds only under contractor
per-delivery pay below full employee cost, or batching/density pushing deliveries/hour far
higher. Employment-model regulation and courier productivity are first-order risks, ahead
of promo optimization. Stress test: courier +20% cuts P(positive) to 71%; combined downside
(courier +20%, promo +50%, take rate -3pp) flips median contribution to EUR -0.54.

## Sensitivity summary (modeled layer)
- Correlated Monte Carlo (Gaussian copula, assumed correlations): median EUR 1.84,
  P(positive) 92% vs 87% independent. The narrowing is an assumption effect, not evidence.
- Tornado (Spearman): delivery fee +0.54, courier -0.35, take rate +0.29, AOV +0.27,
  promo -0.22. Guardrails bind fees, courier cost, promo discipline first.
- LTV/CAC: P(LTV>CAC) about 60% under stated assumptions. Scale only after pilot-measured
  repeat and CAC replace assumptions.

## Causal pilot design (stronger)
Cluster-randomized geohash/aoi rollout (3,550 aoi clusters observed in TRD as design
analogue), 4-week pre-period, pre-trend placebo on contribution/order and repeat, CUPED
adjustment on pre-period orders, cluster-robust inference with minimum 8 clusters/arm
regardless of formula, ICC grid power (0.2 SD needs 5/9/21 clusters/arm at ICC
0.01/0.02/0.05, 500 orders/cluster), guardrail floors and stop rule in robustness.json.
Empirical aoi count ICC (0.90) reflects unequal aoi sizes, not outcome ICC; it is reported
in summary.json with that warning and is not used for power. Outcome ICC is a pilot pre-period output.

## Stockholm status
Delivery Hero DHRD (MIT) remains the European target core. Official Drive hosting required
access approval in Dec 2026 (upstream issue #1); no access request has been sent and no
Stockholm findings are claimed. Pipeline ingests `data/dhrd/` automatically if access is
granted through legitimate channels. Eurostat calibration bounds assumptions; it does not
substitute for European order-level data.

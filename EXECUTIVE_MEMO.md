# Executive Memo - European Delivery Strategy (Real Core)

## Recommendation
Concentrate expansion in top-ranked districts (district 0 first, score 0.90),
release budget in tranches, and stop scaling any district where modeled contribution per order or observed repeat
falls below guardrails for two consecutive periods. Promo discipline before growth spend.

## Observed (real data)
- TRD Meituan takeout: 1,068,495 orders, 200,000 users, 3,252 active vendors,
  11 districts, 2021-03-01 to 2021-03-21 (CC BY 4.0).
- Sampling caveat: minimum 2 orders per user. Retention/cohort results are conditional on a repeat-user sample.
- Supply fragmentation: district vendor HHI 0.0018-0.0054; no vendor dominates.
- Olist marketplace: 99,441 orders, freight/GMV 16.6%, repeat customer rate 3.1% (CC BY-NC-SA).

## Modeled (assumptions, not observed)
- EU contribution/order median EUR 1.85, P(positive) 87%, p5 EUR -0.79.
- Break-even courier cost EUR 7.23 at median assumptions.
- P(LTV>CAC) 59% under stated triangular assumptions.

## Delivery Hero Stockholm status
DHRD (MIT) is the European target core. Official Drive folder required access approval in Dec 2026
(deliveryhero/dh-reco-dataset issue #1). Pipeline ingests Stockholm files automatically when placed in data/dhrd/.
No Stockholm findings are claimed until that data is actually analyzed.

## Robustness and European calibration
- District ranking bootstrap (B=200): district 0 rank 1 P=1.00, district 6 rank 2, district 9 top-3 P=0.97.
- Price-proxy sensitivity: mean order value proxy -23% to +19% across midpoint vectors; counts unaffected.
- Correlated Monte Carlo P(positive) 92% vs 87% independent is an assumption effect, not evidence.
- Combined downside stress median contribution EUR -0.54/order.
- OBSERVED Eurostat: transport labour cost NL EUR 41/h, DE 35.8, SE 38.3, PL 17.9; density NL 529.5/km2.
  Employee-cost courier economics exceed break-even EUR 7.23 in NL/DE/SE at 2-3 deliveries/hour:
  employment model and courier productivity are first-order risks. See TRANSFERABILITY.md.

## Risks
Geography transfer (Beijing/Brazil to Europe), 3-week window, price-band proxy, modeled fees/costs, causal limits.
Mitigation: DiD pilot with guardrails before scale.

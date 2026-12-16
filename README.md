# European Delivery Strategy — Real Orders, Modeled Economics

![Real orders](https://img.shields.io/badge/real_orders-1.17M-teal)
![SQL queries](https://img.shields.io/badge/SQL_queries-25-navy)
![Labels](https://img.shields.io/badge/observed%2Fderived%2Fmodeled-labeled-amber)
![License](https://img.shields.io/badge/code-MIT-green)
![Tests](https://img.shields.io/badge/tests-verify.py-blue)

Independent strategy & operations research: **real order-level data core, clearly labeled modeled
European unit-economics layer.** Built to answer Where to Play / How to Win for a delivery marketplace
with evidence, uncertainty, and guardrails — not invented precision.

## Observed vs modeled (read first)

| Layer | Source | License | What it proves |
|---|---|---|---|
| **Observed** takeout orders | Meituan Takeout Recommendation Dataset (TRD), Zenodo 8025855 | CC BY 4.0 | 1,068,495 real orders, 200,000 users, 3,252 active vendors, 11 Beijing districts, 1–21 Mar 2021: demand, cohorts, repeat, vendor concentration, daypart, price bands |
| **Observed** marketplace money | Olist Brazilian e-commerce | CC BY-NC-SA 4.0 | 99,441 real orders with price, freight, payment, seller, geography, delivery promise |
| **Target** European core | Delivery Hero DHRD Stockholm | MIT | Pipeline ready; official Drive folder required access approval in Dec 2026 (issue #1). **No Stockholm findings claimed until analyzed.** |
| **Observed** EU calibration | Eurostat API (earn_mw_cur, lc_lci_lev, demo_r_d3dens, nama_10_pc) | Free reuse with attribution | NL/DE/SE/IT/ES/PL wages, labour costs, density, GDP/capita bounding modeled assumptions |
| **Modeled** EU economics | Triangular assumptions in Excel model | — | Contribution/order, CAC/LTV, break-evens, Monte Carlo. Fees, promos, courier costs, CAC are **not** in any source dataset. |

**Sampling caveat:** TRD train sample has minimum 2 orders per user (repeat-user sample).
Retention is conditional on that sample, never population retention.

## Headline findings
- Supply is fragmented: district vendor HHI 0.0018–0.0054, top vendor under 0.5% of orders.
  Win on discovery, reliability, retention — not exclusive supply.
- District expansion score (derived from observed demand/repeat/price/supply/concentration)
  ranks district 0 first, district 6 second. Full ranking in `results/08_district_expansion_scoring.csv`.
- Olist freight is 16.6% of GMV overall and varies sharply by category: delivery-cost discipline is category-specific.
- Modeled EU contribution: median about EUR 1.87/order, P(positive) about 87% independent draws,
  92% under assumed hedging correlations (assumption effect, not evidence), combined downside
  stress median EUR -0.54. Break-even courier cost about EUR 7.23 at mode assumptions.
- Eurostat calibration challenges the model: employee transport labour cost NL EUR 41/h, DE 35.8,
  SE 38.3 implies EUR 6-20/delivery at 2-3 deliveries/hour, above break-even in NL/DE/SE.
  Employment model and courier productivity are first-order risks. See TRANSFERABILITY.md.
- District ranking stability: user-cluster bootstrap B=200, district 0 rank 1 P=1.00,
  district 6 rank 2, district 9 top-3 P=0.97. Price-proxy sensitivity -23% to +19% on spend level.

## Deliverables
- `queries/` 25 tough SQL queries (windows, cohorts, cumulative LTV proxy, Pareto, HHI,
  expansion scoring PERCENT_RANK, churn anti-join, daypart, cuisine gap, seller concentration,
  delivery promise, category freight burden), results in `results/`
- `analysis.py` bootstrap CIs, Kaplan-Meier time-to-second-order with censoring, OLS with
  standard errors, Monte Carlo contribution/LTV-CAC, DiD pilot power
- `model/european_delivery_model.xlsx` assumptions, Monte Carlo, scoring, live scenario formulas
- `dashboard/index.html` + charts, `presentation/` 10-slide deck PDF, `EXECUTIVE_MEMO.md`
- `INTERVIEW_DEFENSE.md` 25 questions, `DEFENSE_REHEARSAL.md` timed drills + rubric,
  `TRANSFERABILITY.md` Beijing/Brazil to Europe validation, `DATA_PROVENANCE.md` sources/hashes/licenses

## Rebuild
```bash
pip install -r requirements.txt
python download_data.py        # real data into data/ (gitignored), hashes in manifest
python build_warehouse.py      # SQLite warehouse.db
python run_queries.py          # 25 SQL queries -> results/
python robustness.py           # sensitivity, ranking bootstrap, correlated MC, DiD grid
python europe_calibration.py   # Eurostat observed calibration snapshot
python analysis.py             # statistics + modeled layer -> results/summary.json
python make_deliverables.py    # Excel, dashboard, deck, memo
python verify.py
```

## Appendix references (not the core)
Synthetic Marketplace Strategy & Operations project and ChatGPT public-data Delivery Hero frame
are method/strategy appendices only. This repo's core is real orders; synthetic data proves method,
public filings prove context, neither is presented as observed marketplace demand.

## Citation
TRD: Liu, Yijian (2023), Takeout Recommendation Dataset, Zenodo DOI 10.5281/zenodo.8025855, CC BY 4.0.
Olist Brazilian E-Commerce Public Dataset, CC BY-NC-SA 4.0.
DHRD: Assylbekov et al. (2023), RecSys, DOI 10.1145/3604915.3610242, MIT.
Code MIT licensed; datasets retain their own licenses. Raw data not redistributed.

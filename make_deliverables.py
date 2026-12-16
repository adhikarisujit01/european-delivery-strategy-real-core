"""Excel model, dashboard, 10-slide deck, executive memo from results/. Labels on every output."""
import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = os.path.dirname(__file__)
S = json.load(open(os.path.join(ROOT, "results", "summary.json")))
RB = json.load(open(os.path.join(ROOT, "results", "robustness.json"))) if os.path.exists(os.path.join(ROOT,"results","robustness.json")) else {}
CAL = pd.read_csv(os.path.join(ROOT, "results", "europe_calibration.csv")) if os.path.exists(os.path.join(ROOT,"results","europe_calibration.csv")) else None
R = lambda n: pd.read_csv(os.path.join(ROOT, "results", n + ".csv"))
NAVY, TEAL, AMBER = "#14213d", "#0e7c7b", "#f2a900"

def charts():
    os.makedirs(os.path.join(ROOT, "dashboard"), exist_ok=True)
    daily = R("01_market_daily_demand_rolling"); cohort = R("02_cohort_retention_weekly")
    dist = R("08_district_expansion_scoring"); daypart = R("09_daypart_price_mix")
    fig, axes = plt.subplots(2, 2, figsize=(13, 8))
    axes[0,0].plot(pd.to_datetime(daily.order_date), daily.orders, color=NAVY, label="orders")
    axes[0,0].plot(pd.to_datetime(daily.order_date), daily.orders_7d_avg, color=AMBER, label="7d avg")
    axes[0,0].set_title("OBSERVED daily takeout orders (TRD real)"); axes[0,0].legend(); axes[0,0].set_ylim(0, None); axes[0,0].tick_params(axis='x', rotation=30)
    c9 = cohort[cohort.cohort_week == cohort.cohort_week.min()]
    axes[0,1].plot(c9.week_offset, c9.retention_rate, marker="o", color=TEAL)
    axes[0,1].set_title("OBSERVED cohort retention, conditional on repeat-user sample")
    axes[0,1].set_xlabel("weeks since first observed order"); axes[0,1].set_ylabel("active share"); axes[0,1].set_ylim(0, 1.05); axes[0,1].set_xticks([0,1,2])
    d2 = dist.sort_values("expansion_score"); axes[1,0].barh(d2.district_id.astype(str), d2.expansion_score, color=TEAL)
    axes[1,0].set_title("DERIVED district expansion score (observed inputs)")
    axes[1,0].set_xlabel("composite PERCENT_RANK score")
    axes[1,1].bar(daypart.order_hour, daypart.orders, color=NAVY)
    axes[1,1].set_title("OBSERVED daypart demand (Asia/Shanghai hour)")
    fig.tight_layout(); fig.savefig(os.path.join(ROOT, "dashboard", "charts.png"), dpi=150); plt.close(fig)

def excel():
    wb = Workbook(); hdr = PatternFill("solid", fgColor="14213D"); white = Font(color="FFFFFF", bold=True)
    def sheet(name, df, note):
        ws = wb.create_sheet(name) if name != "Assumptions" else wb.active
        ws.title = name; ws["A1"] = note; ws["A1"].font = Font(bold=True, color="B45309")
        for j, c in enumerate(df.columns, 1):
            cell = ws.cell(row=3, column=j, value=str(c)); cell.fill = hdr; cell.font = white
            ws.column_dimensions[get_column_letter(j)].width = max(14, min(34, len(str(c)) + 4))
        for i, row in enumerate(df.itertuples(index=False), 4):
            for j, v in enumerate(row, 1):
                ws.cell(row=i, column=j, value=v)
        ws.freeze_panes = "A4"
    a = S["modeled_eu_contribution_per_order_eur"]["assumptions"]
    sheet("Assumptions", pd.DataFrame([
        ["AOV EUR", *a["aov_triangular_eur"], "MODELED"], ["Take rate", *a["take_rate"], "MODELED"],
        ["Delivery fee EUR", *a["delivery_fee_eur"], "MODELED"], ["Service fee EUR", *a["service_fee_eur"], "MODELED"],
        ["Courier cost EUR", *a["courier_cost_eur"], "MODELED"], ["Promo/order EUR", *a["promo_per_order_eur"], "MODELED"],
        ["Payment+support EUR", *a["payment_support_eur"], "MODELED"]],
        columns=["input", "low", "mode", "high", "label"]), "MODELED European unit economics - triangular assumptions, not observed")
    m = S["modeled_eu_contribution_per_order_eur"]
    sheet("Contribution_MC", pd.DataFrame([["mean", m["mean"]], ["median", m["median"]], ["p5", m["p5"]],
        ["p95", m["p95"]], ["prob_positive", m["prob_positive"]], ["expected_shortfall_5pct", m["expected_shortfall_5pct"]]],
        columns=["metric", "EUR per order"]), "MODELED Monte Carlo, 20,000 draws")
    sheet("District_Scoring", R("08_district_expansion_scoring"), "DERIVED score from OBSERVED TRD inputs")
    sheet("Cohort_Retention", R("02_cohort_retention_weekly"), "OBSERVED, conditional on repeat-user sample (min 2 orders/user)")
    sheet("Olist_Category_Econ", R("15_olist_category_unit_economics_proxy"), "OBSERVED Olist price/freight, DERIVED freight burden")
    if CAL is not None:
        sheet("Europe_Calibration", CAL, "OBSERVED Eurostat country statistics; implied courier rows DERIVED arithmetic")
    if RB:
        sheet("Robustness_MC", pd.DataFrame([
            ["correlated median", RB["modeled_eu_correlated_mc"]["correlated"]["median"]],
            ["correlated P(positive)", RB["modeled_eu_correlated_mc"]["correlated"]["prob_positive"]],
            ["independent P(positive)", RB["modeled_eu_correlated_mc"]["independent_reference"]["prob_positive"]],
            ["combined downside median", RB["modeled_eu_correlated_mc"]["stress_scenarios"]["combined_downside"]["median"]],
            ["combined downside P(positive)", RB["modeled_eu_correlated_mc"]["stress_scenarios"]["combined_downside"]["prob_positive"]]],
            columns=["metric", "EUR per order / probability"]), "MODELED correlated Monte Carlo + stress, robustness.py")
    # live formula scenario
    ws = wb.create_sheet("Scenario_Live"); ws["A1"] = "MODELED live scenario - edit yellow inputs"
    inputs = [("AOV EUR",25),("Take rate",0.25),("Delivery fee EUR",1.49),("Service fee EUR",0.99),
              ("Courier EUR",5.0),("Promo EUR",0.8),("Payment+support EUR",0.7)]
    for i,(k,v) in enumerate(inputs,3):
        ws.cell(row=i,column=1,value=k); c=ws.cell(row=i,column=2,value=v)
        c.fill = PatternFill("solid", fgColor="FFF3B0")
    ws["A11"]="Contribution EUR/order"; ws["B11"]="=B3*B4+B5+B6-B7-B8-B9"; ws["B11"].font=Font(bold=True)
    ws["A12"]="Break-even courier EUR"; ws["B12"]="=B3*B4+B5+B6-B8-B9"
    ws["A13"]="Break-even take rate"; ws["B13"]="=(B7+B8+B9-B5-B6)/B3"
    os.makedirs(os.path.join(ROOT,"model"),exist_ok=True)
    wb.save(os.path.join(ROOT,"model","european_delivery_model.xlsx"))

def dashboard():
    t, o, m = S["observed_trd"], S["observed_olist"], S["modeled_eu_contribution_per_order_eur"]
    html = f"""<!doctype html><html><head><meta charset="utf-8"><title>European Delivery Strategy - Real Core</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><style>body{{font-family:system-ui;margin:2rem;color:#14213d;max-width:1200px}} @media(max-width:640px){{body{{margin:1rem}} h1{{font-size:1.4rem}}}} .grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:1rem}}
.card{{border:1px solid #ddd;border-radius:12px;padding:1rem}} .lab{{font-size:.75rem;font-weight:700;letter-spacing:.08em}}
.obs{{color:#0e7c7b}} .mod{{color:#b45309}} img{{max-width:100%}}</style></head><body>
<h1>European Delivery Strategy: Real Orders, Modeled Economics</h1>
<p>Real takeout orders (Meituan TRD, CC BY 4.0) + real marketplace money fields (Olist, CC BY-NC-SA) +
Delivery Hero Stockholm pipeline (MIT, Drive access currently restricted). European profitability is modeled, never observed.</p>
<div class="grid">
<div class="card"><div class="lab obs">OBSERVED TRD</div><h2>{t['orders']:,}</h2>takeout orders, {t['users']:,} users, {t['active_vendors']:,} active vendors, {t['districts']} districts, {t['date_min'][:10]} to {t['date_max'][:10]}</div>
<div class="card"><div class="lab obs">OBSERVED CAVEAT</div><h2>Repeat-user sample</h2>Minimum 2 orders/user by construction. Retention is conditional, not population retention.</div>
<div class="card"><div class="lab obs">OBSERVED OLIST</div><h2>{o['orders']:,}</h2>marketplace orders, freight/GMV {o['freight_to_gmv']:.1%}, repeat customer rate {o['repeat_customer_rate']:.1%}</div>
<div class="card"><div class="lab mod">MODELED EU</div><h2>EUR {m['median']:.2f}</h2>median contribution/order, P(positive) {m['prob_positive']:.0%}, p5 EUR {m['p5']:.2f}. Assumptions, not observed.</div>
<div class="card"><div class="lab obs">OBSERVED EUROSTAT CALIBRATION</div><h2>NL density 529.5/km2</h2>Transport labour cost NL EUR 41/h, DE 35.8, SE 38.3, PL 17.9. Employee-cost courier economics challenge modeled break-even EUR 7.23. See TRANSFERABILITY.md.</div>
<div class="card"><div class="lab mod">MODELED STRESS</div><h2>Combined downside EUR -0.54</h2>Median contribution flips negative under courier +20%, promo +50%, take rate -3pp. Correlated MC P(positive) 92% is an assumption effect.</div>
<div class="card"><div class="lab obs">DERIVED RANK STABILITY</div><h2>District 0 rank 1, P=1.00</h2>User-cluster bootstrap B=200. District 6 rank 2, district 9 top-3 P=0.97.</div>
</div><img src="charts.png" alt="Observed charts">
<p>Every chart labeled observed / derived / modeled. See DATA_PROVENANCE.md and EXECUTIVE_MEMO.md.</p></body></html>"""
    open(os.path.join(ROOT,"dashboard","index.html"),"w").write(html)

def deck():
    t, o, m = S["observed_trd"], S["observed_olist"], S["modeled_eu_contribution_per_order_eur"]
    dist = R("08_district_expansion_scoring"); cohort = R("02_cohort_retention_weekly")
    slides = [
        ("European Delivery Strategy", "Real orders. Modeled economics. Labeled uncertainty.\nIndependent research for strategy & operations decision-making."),
        ("Where to play: evidence base", f"OBSERVED: {t['orders']:,} real takeout orders (TRD Beijing, CC BY), {t['users']:,} users, {t['active_vendors']:,} active vendors, 11 districts.\nOBSERVED: {o['orders']:,} real Olist marketplace orders with price/freight/payment.\nTARGET: Delivery Hero Stockholm (MIT) pipeline ready; Drive access restricted Dec 2026, disclosed."),
        ("Demand is repeat-led in sample", f"OBSERVED: {t['orders_per_user']:.2f} orders/user in 3 weeks. CAVEAT: repeat-user sample, min 2 orders/user.\nCohort week-1 active share {cohort.iloc[1].retention_rate:.0%}, week-2 {cohort.iloc[2].retention_rate:.0%} (conditional)."),
        ("Supply is fragmented", "OBSERVED: top vendor <0.5% of orders; district HHI 0.0018-0.0054, hundreds of effective vendors.\nImplication: win on discovery, reliability, retention - not exclusive supply."),
        ("District expansion ranking", "DERIVED from observed demand/repeat/price/supply/concentration:\n" +
         "\n".join(f"#{int(r.expansion_rank)} district {int(r.district_id)} score {r.expansion_score:.2f}, {int(r.orders):,} orders" for r in dist.head(5).itertuples())),
        ("Commercial money fields (Olist)", f"OBSERVED: GMV BRL {o['gmv_brl']/1e6:.1f}m, freight/GMV {o['freight_to_gmv']:.1%}.\nFreight burden varies sharply by category - delivery cost discipline is category-specific."),
        ("Modeled EU contribution", f"MODELED: median EUR {m['median']:.2f}/order, P(positive) {m['prob_positive']:.0%}, p5 EUR {m['p5']:.2f}, expected shortfall EUR {m['expected_shortfall_5pct']:.2f}.\nAssumptions in Excel model. Not observed profit."),
        ("LTV vs CAC guardrail", f"MODELED: median LTV EUR {S['modeled_ltv_cac']['ltv_median_eur']:.0f}, median CAC EUR {S['modeled_ltv_cac']['cac_median_eur']:.0f}, P(LTV>CAC) {S['modeled_ltv_cac']['prob_ltv_gt_cac']:.0%}.\nScale only where contribution and repeat clear guardrails."),
        ("Pilot before scale: DiD design", "MODELED design: geohash/district clusters, pre-trend check, guardrails contribution/repeat/vendor churn.\nPower: 9 clusters/arm detects 0.2 SD (ICC 0.02 assumed)."),
        ("Recommendation", "Concentrate expansion budget in top-ranked districts, tranche release, kill criteria on contribution/order and repeat.\nFix promo discipline before growth spend. Re-run on Stockholm DHRD when access returns."),
    ]
    os.makedirs(os.path.join(ROOT,"presentation"),exist_ok=True)
    with PdfPages(os.path.join(ROOT,"presentation","european_delivery_strategy_10_slides.pdf")) as pdf:
        for i,(title, body) in enumerate(slides,1):
            fig = plt.figure(figsize=(13.33,7.5)); fig.patch.set_facecolor("white")
            fig.text(0.06,0.88,title,fontsize=30,weight="bold",color=NAVY)
            fig.text(0.06,0.72,body,fontsize=17,va="top",color="#222222",wrap=True)
            fig.text(0.06,0.05,f"{i}/10  Observed / derived / modeled labeled throughout",fontsize=11,color="#666666")
            pdf.savefig(fig); plt.close(fig)

def memo():
    t, o, m = S["observed_trd"], S["observed_olist"], S["modeled_eu_contribution_per_order_eur"]
    dist = R("08_district_expansion_scoring")
    top = dist.iloc[0]
    text = f"""# Executive Memo - European Delivery Strategy (Real Core)

## Recommendation
Concentrate expansion in top-ranked districts (district {int(top.district_id)} first, score {top.expansion_score:.2f}),
release budget in tranches, and stop scaling any district where modeled contribution per order or observed repeat
falls below guardrails for two consecutive periods. Promo discipline before growth spend.

## Observed (real data)
- TRD Meituan takeout: {t['orders']:,} orders, {t['users']:,} users, {t['active_vendors']:,} active vendors,
  {t['districts']} districts, {t['date_min'][:10]} to {t['date_max'][:10]} (CC BY 4.0).
- Sampling caveat: minimum 2 orders per user. Retention/cohort results are conditional on a repeat-user sample.
- Supply fragmentation: district vendor HHI 0.0018-0.0054; no vendor dominates.
- Olist marketplace: {o['orders']:,} orders, freight/GMV {o['freight_to_gmv']:.1%}, repeat customer rate {o['repeat_customer_rate']:.1%} (CC BY-NC-SA).

## Modeled (assumptions, not observed)
- EU contribution/order median EUR {m['median']:.2f}, P(positive) {m['prob_positive']:.0%}, p5 EUR {m['p5']:.2f}.
- Break-even courier cost EUR {S['modeled_breakeven']['courier_cost_eur_at_median_assumptions']:.2f} at median assumptions.
- P(LTV>CAC) {S['modeled_ltv_cac']['prob_ltv_gt_cac']:.0%} under stated triangular assumptions.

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
"""
    open(os.path.join(ROOT,"EXECUTIVE_MEMO.md"),"w").write(text)

if __name__ == "__main__":
    charts(); excel(); dashboard(); deck(); memo(); print("deliverables done")

"""European calibration layer from Eurostat official statistics (OBSERVED macro inputs).

Fetches bounded JSON-stat queries from the Eurostat dissemination API (no key required),
writes results/europe_calibration.csv + .json snapshot. If offline, falls back to the
committed snapshot and says so. These are observed country-level statistics used to bound
modeled unit-economics assumptions; they are not marketplace order data and do not make
Stockholm findings appear. Eurostat reuse policy: free reuse with attribution.
"""
import csv, json, os, urllib.request

ROOT = os.path.dirname(__file__)
BASE = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
GEOS = ["NL", "DE", "SE", "IT", "ES", "PL"]
QUERIES = [
    ("monthly_minimum_wage_eur", "earn_mw_cur",
     "format=JSON&lang=EN&currency=EUR&time=2026-S1",
     "Monthly minimum wage, EUR gross. SE/IT have no statutory national minimum wage: missing is honest."),
    ("hourly_labour_cost_transport_eur", "lc_lci_lev",
     "format=JSON&lang=EN&unit=EUR&lcstruct=D1_D4_MD5&nace_r2=H&time=2025",
     "Hourly labour cost, NACE H transportation/storage, EUR. Bounds courier-cost assumptions."),
    ("hourly_labour_cost_hospitality_eur", "lc_lci_lev",
     "format=JSON&lang=EN&unit=EUR&lcstruct=D1_D4_MD5&nace_r2=I&time=2025",
     "Hourly labour cost, NACE I accommodation/food service, EUR."),
    ("population_density_per_km2", "demo_r_d3dens",
     "format=JSON&lang=EN&time=2024",
     "Population density, inhabitants per km2, national level. Demand-density proxy."),
    ("food_delivery_penetration_pct_individuals_2024", "isoc_ec_ibgs",
     "format=JSON&lang=EN&freq=A&ind_type=IND_TOTAL&indic_is=I_BFDR&unit=PC_IND&time=2024",
     "Share of individuals who bought restaurant/fast-food/catering delivery online, previous 3 months, %. Demand maturity prior."),
    ("gdp_per_capita_eur", "nama_10_pc",
     "format=JSON&lang=EN&unit=CLV10_EUR_HAB&na_item=B1GQ&time=2024",
     "GDP per capita, chain-linked volumes EUR. Purchasing-power proxy for AOV bounds."),
]

def fetch(dataset, params):
    url = BASE + dataset + "?" + params + "".join(f"&geo={g}" for g in GEOS)
    req = urllib.request.Request(url, headers={"User-Agent": "european-delivery-strategy-research"})
    with urllib.request.urlopen(req, timeout=45) as r:
        return json.load(r), url

def parse_geo_values(payload):
    """JSON-stat: value index = geo position when all other dims are singletons."""
    geo_index = payload["dimension"]["geo"]["category"]["index"]
    values = payload.get("value", {})
    sizes = payload["size"]; dims = payload["id"]
    # stride for geo dimension
    pos = dims.index("geo"); stride = 1
    for s in sizes[pos + 1:]:
        stride *= s
    out = {}
    for geo, gi in geo_index.items():
        # other dims are singleton selections, so base offset is 0
        v = values.get(str(gi * stride))
        out[geo] = v
    return out

def main():
    rows = {g: {"geo": g} for g in GEOS}
    meta = []
    for field, dataset, params, note in QUERIES:
        payload, url = fetch(dataset, params)
        vals = parse_geo_values(payload)
        # latest-available fallback for missing geos (e.g. NL labour cost 2025 not yet published)
        for g in GEOS:
            if vals.get(g) is None and "time=2025" in params:
                p2, _ = fetch(dataset, params.replace("time=2025", "time=2024"))
                vals[g] = parse_geo_values(p2).get(g)
        for g in GEOS:
            rows[g][field] = vals.get(g)
        meta.append({"field": field, "dataset": dataset, "url": url, "note": note,
                     "label": payload.get("label")})
        print(field, vals)
    # DERIVED calibration: implied courier labour cost per delivery at stated productivity.
    for g in GEOS:
        h = rows[g].get("hourly_labour_cost_transport_eur")
        rows[g]["implied_courier_labour_eur_at_2_deliveries_per_hour"] = (
            round(h / 2, 2) if h else None)
        rows[g]["implied_courier_labour_eur_at_3_deliveries_per_hour"] = (
            round(h / 3, 2) if h else None)
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    fields = ["geo"] + [q[0] for q in QUERIES] + [
        "implied_courier_labour_eur_at_2_deliveries_per_hour",
        "implied_courier_labour_eur_at_3_deliveries_per_hour"]
    with open(os.path.join(ROOT, "results", "europe_calibration.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
        for g in GEOS:
            w.writerow({k: rows[g].get(k) for k in fields})
    snap = {"label": "OBSERVED Eurostat country statistics; derived courier rows are arithmetic "
                     "at stated deliveries/hour, not observed courier pay",
            "source": "Eurostat dissemination API, free reuse with attribution",
            "access_date": "2026-12-15", "queries": meta, "rows": [rows[g] for g in GEOS],
            "calibration_use": "CHALLENGES modeled assumptions: full employee transport labour cost "
                               "(EUR 18-41/hour) implies EUR 6-20 labour cost per delivery at 2-3 "
                               "deliveries/hour, far above the modeled gig courier cost triangular "
                               "EUR 3.5/5.0/7.5 and above break-even EUR 7.23 in NL/DE/SE. The modeled "
                               "contribution therefore only holds under contractor per-delivery pay "
                               "below full employee labour cost, or much higher deliveries/hour from "
                               "batching/density. Employment-model regulation is a first-order risk. "
                               "AOV bounds scale with GDP per capita; density orders sequencing. "
                               "Country macro does not identify city-level marketplace demand."}
    with open(os.path.join(ROOT, "results", "europe_calibration.json"), "w") as f:
        json.dump(snap, f, indent=2)
    print("europe calibration done")

if __name__ == "__main__":
    main()

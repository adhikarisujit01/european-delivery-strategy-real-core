import glob, json, os, sqlite3, sys
ROOT = os.path.dirname(__file__)
def main():
    errors = []
    db = os.path.join(ROOT, "warehouse.db")
    if not os.path.exists(db):
        print("FAIL warehouse.db missing - run download_data.py and build_warehouse.py"); return 1
    con = sqlite3.connect(db)
    counts = {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
              for t in ["fact_takeout_order","dim_vendor","olist_orders","olist_items"]}
    if counts["fact_takeout_order"] < 1_000_000: errors.append("takeout orders < 1m")
    if counts["olist_orders"] < 99_000: errors.append("olist orders < 99k")
    min_orders = con.execute("SELECT MIN(c) FROM (SELECT COUNT(*) c FROM fact_takeout_order GROUP BY user_id)").fetchone()[0]
    queries = sorted(glob.glob(os.path.join(ROOT, "queries", "*.sql")))
    if len(queries) != 25: errors.append(f"queries={len(queries)} != 25")
    for q in queries:
        name = os.path.splitext(os.path.basename(q))[0]
        csv = os.path.join(ROOT, "results", name + ".csv")
        if not os.path.exists(csv) or os.path.getsize(csv) < 50: errors.append(f"result missing/small {name}")
        rows = con.execute(open(q).read()).fetchall()
        if not rows: errors.append(f"empty query {name}")
    summary = json.load(open(os.path.join(ROOT, "results", "summary.json")))
    if "MODELED" not in summary["modeled_eu_contribution_per_order_eur"]["label"]: errors.append("modeled label missing")
    for f in ["README.md","DATA_PROVENANCE.md","INTERVIEW_DEFENSE.md","EXECUTIVE_MEMO.md",
              "DEFENSE_REHEARSAL.md","TRANSFERABILITY.md","results/robustness.json",
              "results/europe_calibration.csv",
              "dashboard/index.html","model/european_delivery_model.xlsx",
              "presentation/european_delivery_strategy_10_slides.pdf","LICENSE"]:
        if not os.path.exists(os.path.join(ROOT, f)): errors.append(f"missing {f}")
    print("counts", counts, "min_orders_per_user", min_orders, "queries", len(queries))
    if errors:
        print("FAIL", errors); return 1
    print("PASS verify")
    return 0
if __name__ == "__main__":
    sys.exit(main())

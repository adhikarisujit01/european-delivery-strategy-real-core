"""Build SQLite warehouse from real data in data/. Grain stated per table."""
import os, sqlite3
import pandas as pd

ROOT = os.path.dirname(__file__)
DATA = os.path.join(ROOT, "data")
DB = os.path.join(ROOT, "warehouse.db")

PRICE_MID = {"<29": 22.0, "[29,36)": 32.5, "[36,49)": 42.5, "[49,65)": 57.0, ">=65": 80.0}  # derived proxy, CNY

def main():
    if os.path.exists(DB):
        os.remove(DB)
    con = sqlite3.connect(DB)
    # --- TRD real takeout orders: one row per order ---
    o = pd.read_csv(os.path.join(DATA, "orders_train.txt"), sep="\t", low_memory=False)
    o["order_date"] = pd.to_datetime(o["dt"].astype(str), format="%Y%m%d")
    o["order_hour"] = pd.to_datetime(o["order_timestamp"], unit="s", utc=True).dt.tz_convert("Asia/Shanghai").dt.hour
    o["price_mid_cny"] = o["order_price_interval"].map(PRICE_MID)
    o["price_band_rank"] = o["order_price_interval"].map({"<29":1,"[29,36)":2,"[36,49)":3,"[49,65)":4,">=65":5})
    o = o.rename(columns={"wm_order_id":"order_id","wm_poi_id":"vendor_id","aor_id":"district_id"})
    o[["order_id","user_id","vendor_id","district_id","order_price_interval","price_mid_cny",
       "price_band_rank","order_timestamp","order_date","order_hour","ord_period_name","aoi_id"]] \
        .to_sql("fact_takeout_order", con, index=False)
    p = pd.read_csv(os.path.join(DATA, "pois.txt"), sep="\t", low_memory=False)
    p = p.rename(columns={"wm_poi_id":"vendor_id","primary_first_tag_name":"cuisine_id","aor_id":"district_id"})
    p[["vendor_id","cuisine_id","primary_second_tag_name","poi_brand_id","district_id",
       "poi_score","delivery_comment_avg_score","food_comment_avg_score"]].to_sql("dim_vendor", con, index=False)
    u = pd.read_csv(os.path.join(DATA, "users.txt"), sep="\t", low_memory=False)
    u.to_sql("dim_user", con, index=False)
    # --- Olist real marketplace: orders / items / customers / sellers / payments ---
    oo = pd.read_csv(os.path.join(DATA, "olist_orders_dataset.csv"), parse_dates=["order_purchase_timestamp","order_delivered_customer_date","order_estimated_delivery_date"])
    oo.to_sql("olist_orders", con, index=False)
    pd.read_csv(os.path.join(DATA, "olist_order_items_dataset.csv")).to_sql("olist_items", con, index=False)
    pd.read_csv(os.path.join(DATA, "olist_customers_dataset.csv")).to_sql("olist_customers", con, index=False)
    pd.read_csv(os.path.join(DATA, "olist_sellers_dataset.csv")).to_sql("olist_sellers", con, index=False)
    pd.read_csv(os.path.join(DATA, "olist_order_payments_dataset.csv")).to_sql("olist_payments", con, index=False)
    pd.read_csv(os.path.join(DATA, "olist_products_dataset.csv")).to_sql("olist_products", con, index=False)
    pd.read_csv(os.path.join(DATA, "product_category_name_translation.csv")).to_sql("category_translation", con, index=False)
    # --- DHRD Stockholm: ingested automatically if access is granted and files placed in data/dhrd/ ---
    dhrd_dir = os.path.join(DATA, "dhrd")
    if os.path.isdir(dhrd_dir):
        for fn in sorted(os.listdir(dhrd_dir)):
            if fn.endswith(".csv"):
                df = pd.read_csv(os.path.join(dhrd_dir, fn), low_memory=False)
                df.to_sql("dhrd_" + os.path.splitext(fn)[0].lower(), con, index=False)
                print("ingested DHRD", fn, len(df))
    for idx in [
        "CREATE INDEX i_t_user ON fact_takeout_order(user_id)",
        "CREATE INDEX i_t_vendor ON fact_takeout_order(vendor_id)",
        "CREATE INDEX i_t_date ON fact_takeout_order(order_date)",
        "CREATE INDEX i_t_district ON fact_takeout_order(district_id)",
        "CREATE INDEX i_o_order ON olist_orders(order_id)",
        "CREATE INDEX i_i_order ON olist_items(order_id)",
        "CREATE INDEX i_i_seller ON olist_items(seller_id)",
    ]:
        con.execute(idx)
    con.commit()
    for t in ["fact_takeout_order","dim_vendor","dim_user","olist_orders","olist_items"]:
        print(t, con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0])
    con.close()

if __name__ == "__main__":
    main()

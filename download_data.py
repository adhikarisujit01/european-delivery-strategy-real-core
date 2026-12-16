"""Download real data cores. No raw data is committed to git.

1) Meituan Takeout Recommendation Dataset (TRD), Zenodo CC BY 4.0 - real takeout orders, Beijing.
2) Olist Brazilian e-commerce, CC BY-NC-SA 4.0 - real marketplace orders with price/freight/payment.
   Canonical source is Kaggle (account required); a public GitHub mirror is used for scripted access.
3) Delivery Hero DHRD Stockholm (MIT) - the European target core. As of Dec 2026 the official
   Google Drive folder requires access approval (see deliveryhero/dh-reco-dataset issue #1),
   so this script attempts the download, records the outcome, and the warehouse builder
   automatically ingests DHRD files if they appear in data/dhrd/.
"""
import hashlib, json, os, sys, urllib.request

DATA = os.path.join(os.path.dirname(__file__), "data")
SOURCES = {
    "orders_train.txt": "https://zenodo.org/api/records/8025855/files/orders_train.txt/content",
    "pois.txt": "https://zenodo.org/api/records/8025855/files/pois.txt/content",
    "users.txt": "https://zenodo.org/api/records/8025855/files/users.txt/content",
}
OLIST_BASE = "https://raw.githubusercontent.com/tunguyenn99/ecommerce-data-modeling/main/dataset/"
OLIST = ["olist_orders_dataset.csv","olist_order_items_dataset.csv","olist_customers_dataset.csv",
         "olist_sellers_dataset.csv","olist_order_payments_dataset.csv","olist_products_dataset.csv",
         "product_category_name_translation.csv"]
DHRD_DRIVE_FOLDER = "1dCUvFVmt9xNOGgadql_O16SwtGy6e_hE"

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def fetch(url, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        print(f"skip (exists) {os.path.basename(dest)}")
        return
    print(f"downloading {os.path.basename(dest)} ...")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=300) as r, open(dest, "wb") as f:
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            f.write(chunk)

def main():
    os.makedirs(DATA, exist_ok=True)
    manifest = {}
    for name, url in SOURCES.items():
        fetch(url, os.path.join(DATA, name))
    for name in OLIST:
        fetch(OLIST_BASE + name, os.path.join(DATA, name))
    for name in sorted(os.listdir(DATA)):
        p = os.path.join(DATA, name)
        if os.path.isfile(p):
            manifest[name] = {"bytes": os.path.getsize(p), "sha256": sha256(p)}
    # DHRD attempt (documented, non-fatal)
    dhrd_status = "not attempted"
    try:
        url = f"https://drive.google.com/embeddedfolderview?id={DHRD_DRIVE_FOLDER}#list"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        html = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "ignore")
        dhrd_status = ("access restricted: Drive requires sign-in/access approval "
                       "(deliveryhero/dh-reco-dataset issue #1)") if "Sign in" in html else "folder reachable - download Stockholm files into data/dhrd/"
    except Exception as e:  # noqa
        dhrd_status = f"attempt failed: {e}"
    manifest["_dhrd_stockholm_status"] = dhrd_status
    with open(os.path.join(DATA, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)
    print(json.dumps(manifest, indent=2))

if __name__ == "__main__":
    sys.exit(main())

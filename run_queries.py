import glob, os, sqlite3
import pandas as pd
ROOT = os.path.dirname(__file__)
def main():
    con = sqlite3.connect(os.path.join(ROOT, "warehouse.db"))
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    for path in sorted(glob.glob(os.path.join(ROOT, "queries", "*.sql"))):
        name = os.path.splitext(os.path.basename(path))[0]
        df = pd.read_sql(open(path).read(), con)
        assert len(df) > 0, f"empty result: {name}"
        df.to_csv(os.path.join(ROOT, "results", name + ".csv"), index=False)
        print(name, len(df), "rows")
    con.close()
if __name__ == "__main__":
    main()

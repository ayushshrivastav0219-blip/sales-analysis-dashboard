"""Load clean data into SQLite, run sql/analysis.sql, export each named query to outputs/."""
from pathlib import Path
import re, sqlite3, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
con = sqlite3.connect(ROOT / "outputs/sales.db")
for n in ["customers", "products", "orders", "order_items", "transactions", "sales_fact"]:
    pd.read_csv(ROOT / f"data/clean/{n}.csv").to_sql(n, con, if_exists="replace", index=False)
sql = (ROOT / "sql/analysis.sql").read_text()
head, *blocks = re.split(r"^-- name: (\w+)\n", sql, flags=re.M)
con.executescript(head)
for name, q in zip(blocks[::2], blocks[1::2]):
    df = pd.read_sql(q, con)
    df.to_csv(ROOT / f"outputs/{name}.csv", index=False)
    if name not in ("by_month", "region_category_month"):
        print(f"\n## {name}\n{df.to_string(index=False)}")
con.close()

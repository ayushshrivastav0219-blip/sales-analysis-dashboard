"""Embed the clean completed-order lines into a standalone HTML dashboard."""
from pathlib import Path
import json, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
f = pd.read_csv(ROOT / "data/clean/sales_fact.csv")
f = f[f.status == "Completed"].copy()
months = sorted(f.order_date.str[:7].unique())
regions = sorted(f.region.unique()); cats = sorted(f.category.unique())
prods = f[["product_name", "category"]].drop_duplicates().sort_values("product_name").values.tolist()
custs = sorted(f.customer_id.unique())
seg = f.drop_duplicates("customer_id").set_index("customer_id").segment
idx = lambda values: {v: i for i, v in enumerate(values)}
m, r, p, c, o = idx(months), idx(regions), idx([x[0] for x in prods]), idx(custs), idx(sorted(f.order_id.unique()))
rows = [[m[t.order_date[:7]], o[t.order_id], c[t.customer_id], r[t.region], p[t.product_name], int(t.quantity),
         round(t.net_sales * 100, 2), round(t.profit * 100, 2)] for t in f.itertuples()]
data = dict(months=months, regions=regions, categories=cats, products=[[n, cats.index(k)] for n, k in prods],
            cust=custs, seg=[["VIP", "High", "Mid", "Low"].index(seg[x]) for x in custs], rows=rows)
html = (ROOT / "src/dashboard_template.html").read_text().replace("/*DATA*/null", json.dumps(data, separators=(",", ":")))
(ROOT / "dashboard/sales_dashboard.html").write_text(html)
print(len(rows), "rows,", round(len(html) / 1024), "KB")

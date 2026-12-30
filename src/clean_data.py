"""Clean the raw CSVs, build the analysis table, and write an audit log of every fix."""
from pathlib import Path
import itertools
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, CLEAN, OUT = ROOT / "data/raw", ROOT / "data/clean", ROOT / "outputs"
CLEAN.mkdir(parents=True, exist_ok=True); OUT.mkdir(exist_ok=True)
log = []
def note(table, issue, rows, action): log.append((table, issue, int(rows), action))

def load(name, key):
    df = pd.read_csv(RAW / f"{name}.csv")
    n = len(df); df = df.drop_duplicates()
    note(name, "Exact duplicate rows", n - len(df), "Removed")
    assert df[key].is_unique, f"{name}: conflicting duplicates on {key}"
    return df.sort_values(key).reset_index(drop=True)

customers = load("customers", "customer_id")
products = load("products", "product_id")
orders = load("orders", "order_id")
items = load("order_items", "order_item_id")
tx = load("transactions", "transaction_id")

# Products: whitespace and casing
canon = {c.lower(): c for c in ["Electronics", "Home & Kitchen", "Fashion", "Beauty", "Sports & Outdoors"]}
fixed = products.category.str.strip().str.lower().map(canon)
note("products", "Inconsistent category casing", (fixed != products.category).sum(), "Mapped to canonical names")
products["category"] = fixed
name = products.product_name.str.strip()
note("products", "Stray spaces in product name", (name != products.product_name).sum(), "Trimmed")
products["product_name"] = name

# Orders: region, dates, status
reg = orders.region.str.strip().str.title()
note("orders", "Inconsistent region casing/spaces", (orders.region.notna() & (reg != orders.region)).sum(), "Standardised")
note("orders", "Missing region", reg.isna().sum(), "Filled from customer master")
orders["region"] = reg.fillna(orders.customer_id.map(customers.set_index("customer_id").region))
iso = pd.to_datetime(orders.order_date, format="%Y-%m-%d", errors="coerce")
alt = pd.to_datetime(orders.order_date, format="%d-%b-%Y", errors="coerce")
note("orders", "Mixed date formats", (iso.isna() & alt.notna()).sum(), "Converted to ISO dates")
orders["order_date"] = iso.fillna(alt)
st = orders.status.str.title()
note("orders", "Inconsistent status casing", (st != orders.status).sum(), "Standardised")
orders["status"] = st

# Items: prices, discounts, quantities
miss = items.unit_price.isna()
note("order_items", "Missing unit price", miss.sum(), "Filled from product list price")
items["unit_price"] = items.unit_price.fillna(items.product_id.map(products.set_index("product_id").list_price))
neg = items.quantity < 0
note("order_items", "Negative quantity", neg.sum(), "Sign corrected")
items["quantity"] = items.quantity.abs()
bad = items.quantity == 999            # placeholder code
nodisc = items.discount.isna()
note("order_items", "Placeholder quantity 999", bad.sum(), "Solved from the payment amount")
note("order_items", "Missing discount", nodisc.sum(), "Solved from the payment amount")
# For each affected order, find the quantity/discount values that reproduce what the customer paid
LEVELS, paid, ambiguous = [0, .05, .10, .20, .30], tx.set_index("order_id").amount, 0
for oid in items.loc[bad | nodisc, "order_id"].unique():
    idx = items.index[items.order_id == oid]
    options = [list(itertools.product([1, 2, 3] if bad[i] else [items.quantity[i]],
                                      LEVELS if nodisc[i] else [items.discount[i]])) for i in idx]
    price = items.unit_price[idx].to_numpy()
    fits = [c for c in itertools.product(*options)
            if abs(sum(q * p * (1 - d) for (q, d), p in zip(c, price)) - paid[oid]) <= 0.011]
    assert fits, f"cannot reconcile {oid}"
    ambiguous += len(fits) > 1
    for i, (q, d) in zip(idx, fits[0]):
        items.loc[i, ["quantity", "discount"]] = q, d
note("order_items", "Orders with more than one possible solution", ambiguous, "First solution used; order total still exact")
items["quantity"] = items.quantity.astype(int)

# Referential integrity and payment reconciliation
assert orders.customer_id.isin(customers.customer_id).all() and orders.order_date.notna().all()
assert items.order_id.isin(orders.order_id).all() and items.product_id.isin(products.product_id).all()
calc = (items.quantity * items.unit_price * (1 - items.discount)).groupby(items.order_id).sum()
diff = (calc.reindex(tx.order_id).values - tx.amount).abs() > 0.02
note("transactions", "Order total differs from payment", diff.sum(), "Reconciliation check after cleaning")

# Analysis table: one row per order line
f = items.merge(orders, on="order_id").merge(products, on="product_id")
f["gross_sales"] = f.quantity * f.unit_price
f["net_sales"] = (f.gross_sales * (1 - f.discount)).round(4)
f["cost"] = f.quantity * f.unit_cost
f["profit"] = (f.net_sales - f.cost).round(4)

# Customer segments: rank by lifetime completed spend
spend = f[f.status == "Completed"].groupby("customer_id").net_sales.sum().sort_values(ascending=False, kind="stable")
pct = np.arange(1, len(spend) + 1) / len(spend)
seg = pd.Series(np.select([pct <= .10, pct <= .30, pct <= .70], ["VIP", "High", "Mid"], "Low"), index=spend.index)
customers["segment"] = customers.customer_id.map(seg).fillna("No completed orders")
f["segment"] = f.customer_id.map(customers.set_index("customer_id").segment)

for n, df in {"customers": customers, "products": products, "orders": orders,
              "order_items": items, "transactions": tx, "sales_fact": f}.items():
    df.to_csv(CLEAN / f"{n}.csv", index=False, date_format="%Y-%m-%d")
pd.DataFrame(log, columns=["table", "issue", "rows_affected", "action"]).to_csv(OUT / "data_quality_log.csv", index=False)
print(pd.DataFrame(log, columns=["table","issue","rows","action"]).to_string(index=False))

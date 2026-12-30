"""Generate a SYNTHETIC eCommerce dataset with deliberate quality defects (seeded, reproducible)."""
from pathlib import Path
import numpy as np, pandas as pd

rng = np.random.default_rng(42)
RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

STATES = {"Northeast": ["New York", "Massachusetts", "Pennsylvania"],
          "South": ["Texas", "Florida", "Georgia"],
          "Midwest": ["Illinois", "Ohio", "Michigan"],
          "West": ["California", "Washington", "Colorado"]}
CATALOG = {  # category: (share of line items, gross margin, {product: list price})
 "Electronics": (.18, .22, {"Wireless Earbuds":79,"Smart Watch":199,"Bluetooth Speaker":59,"4K Monitor":329,"Mechanical Keyboard":99,"Action Camera":249}),
 "Home & Kitchen": (.22, .38, {"Air Fryer":119,"Coffee Maker":89,"Blender":64,"Cookware Set":149,"Robot Vacuum":279,"Knife Block":74}),
 "Fashion": (.27, .52, {"Running Shoes":89,"Denim Jacket":69,"Leather Wallet":39,"Sunglasses":49,"Backpack":59,"Cotton T-Shirt 3-Pack":29}),
 "Beauty": (.18, .58, {"Face Serum":34,"Hair Dryer":69,"Perfume":85,"Skincare Kit":55,"Electric Trimmer":45}),
 "Sports & Outdoors": (.15, .41, {"Yoga Mat":32,"Dumbbell Set":139,"Camping Tent":169,"Water Bottle":24,"Cycling Helmet":54}),
}
products, weights, pid = [], [], 100
for cat, (share, margin, items) in CATALOG.items():
    pop = rng.dirichlet(np.full(len(items), 4.0))
    for (name, price), w in zip(items.items(), pop):
        pid += 1
        products.append((f"P{pid}", name, cat, price, round(price * (1 - margin), 2)))
        weights.append(share * w)
products = pd.DataFrame(products, columns="product_id product_name category list_price unit_cost".split())
weights = np.array(weights) / sum(weights)

N_C = 3000
region = rng.choice(list(STATES), N_C, p=[.24, .31, .17, .28])
customers = pd.DataFrame({
    "customer_id": [f"C{10000+i}" for i in range(N_C)],
    "customer_name": [f"Customer {i:04d}" for i in range(N_C)],
    "region": region,
    "state": [rng.choice(STATES[r]) for r in region],
    "signup_date": (pd.Timestamp("2022-01-01") + pd.to_timedelta(rng.integers(0, 730, N_C), "D")).strftime("%Y-%m-%d"),
})
affinity = rng.gamma(0.8, 1.0, N_C); affinity /= affinity.sum()

days = pd.date_range("2024-01-01", "2025-12-31")
season = np.array([1.0, .9, .95, .98, 1.02, .97, 1.0, 1.03, 1.0, 1.08, 1.45, 1.6])
dw = season[days.month - 1] * (1 + .28 * np.arange(len(days)) / len(days))
N_O = 12000
odate = pd.to_datetime(np.sort(rng.choice(days, N_O, p=dw / dw.sum())))
cust = rng.choice(N_C, N_O, p=affinity)
orders = pd.DataFrame({
    "order_id": [f"O{500000+i}" for i in range(N_O)],
    "customer_id": customers.customer_id.values[cust],
    "order_date": odate.strftime("%Y-%m-%d"),
    "region": region[cust],
    "status": rng.choice(["Completed", "Returned", "Cancelled"], N_O, p=[.91, .05, .04]),
})
n_items = rng.choice([1, 2, 3, 4], N_O, p=[.55, .27, .12, .06])
oi = np.repeat(np.arange(N_O), n_items)
pi = rng.choice(len(products), len(oi), p=weights)
disc = rng.choice([0, .05, .10, .20, .30], len(oi), p=[.55, .15, .15, .10, .05])
q4 = odate.month.values[oi] >= 11
disc = np.where(q4 & (rng.random(len(oi)) < .35), .20, disc)
items = pd.DataFrame({
    "order_item_id": np.arange(1, len(oi) + 1),
    "order_id": orders.order_id.values[oi],
    "product_id": products.product_id.values[pi],
    "quantity": rng.choice([1, 2, 3], len(oi), p=[.76, .18, .06]),
    "unit_price": products.list_price.values[pi].astype(float),
    "discount": disc,
})
amt = (items.quantity * items.unit_price * (1 - items.discount)).groupby(items.order_id).sum().round(2)
tx = pd.DataFrame({
    "transaction_id": [f"T{900000+i}" for i in range(N_O)],
    "order_id": orders.order_id,
    "payment_method": rng.choice(["Card", "PayPal", "Bank Transfer", "Cash on Delivery"], N_O, p=[.58, .24, .08, .10]),
    "amount": amt.reindex(orders.order_id).values,
})

# ---------- inject defects ----------
def pick(df, frac): return rng.choice(df.index, int(len(df) * frac), replace=False)
orders.loc[pick(orders, .03), "region"] = np.nan
i = pick(orders, .06); orders.loc[i, "region"] = orders.loc[i, "region"].str.upper()
i = pick(orders, .04); orders.loc[i, "region"] = " " + orders.loc[i, "region"].str.lower() + " "
i = pick(orders, .10); orders.loc[i, "order_date"] = pd.to_datetime(orders.loc[i, "order_date"]).dt.strftime("%d-%b-%Y")
i = pick(orders, .04); orders.loc[i, "status"] = orders.loc[i, "status"].str.lower()
items.loc[pick(items, .015), "unit_price"] = np.nan
items.loc[pick(items, .02), "discount"] = np.nan   # treated as "no discount" in cleaning
items.loc[pick(items, .002), "quantity"] *= -1     # sign-entry errors
items.loc[pick(items, .001), "quantity"] = 999     # placeholder code
prod_raw = products.copy()
i = pick(prod_raw, .25); prod_raw.loc[i, "category"] = prod_raw.loc[i, "category"].str.upper()
i = pick(prod_raw, .15); prod_raw.loc[i, "product_name"] = "  " + prod_raw.loc[i, "product_name"]
def add_dupes(df, frac):
    return pd.concat([df, df.loc[pick(df, frac)]]).sample(frac=1, random_state=7)

for name, df in {"customers": add_dupes(customers, .02), "products": add_dupes(prod_raw, .08),
                 "orders": add_dupes(orders, .015), "order_items": add_dupes(items, .012),
                 "transactions": add_dupes(tx, .01)}.items():
    df.to_csv(RAW / f"{name}.csv", index=False)
    print(name, len(df))

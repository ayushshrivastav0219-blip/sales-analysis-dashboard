# Power BI build guide

A `.pbix` file is not included: it has to be authored in Power BI Desktop. These steps build it.
The M and DAX here have **not been executed**; check the totals in step 5.

1. **Load**: create the queries in `power_query.m` and point `DataFolder` at `data\clean\`.
2. **Measures and date table**: add `DimDate` and the measures from `measures.dax`. Apply `theme.json` (View > Themes > Browse).
3. **Model** (all one-to-many, single direction):
   `DimDate[Date] → sales_fact[order_date]`, `DimProduct[product_id] → sales_fact[product_id]`,
   `DimCustomer[customer_id] → sales_fact[customer_id]`. Delete any other auto-detected relationship.
4. **Pages**

| Page | Visual | Fields |
|---|---|---|
| Overview | 4 cards | Total Sales, Total Orders, Avg Order Value, Gross Margin % |
| Overview | Line chart | DimDate[Month] · Total Sales |
| Overview | Bar chart | DimProduct[category] · Total Sales |
| Overview | Bar chart | sales_fact[region] · Total Sales |
| Products | Table, Top N = 10 by Total Sales | product_name, Total Sales, Units Sold, Gross Margin % |
| Customers | Scatter | Values: customer_id · X: Total Orders · Y: Total Sales · Legend: segment |
| Summary | Matrix | Rows: region, category, Month · Total Sales, Total Orders, Avg Order Value |

Slicers (sync across pages): DimDate[Date] (between), sales_fact[region], DimProduct[category], DimCustomer[segment].

5. **Check** with no slicers: Total Sales $2,127,264 · Orders 10,916 · AOV $194.88 · Margin 33.2%.
   South $674,175 · Electronics $619,468.

Tableau users: connect to `data/clean/sales_fact.csv`, filter `status = Completed`, and use the same visual list.

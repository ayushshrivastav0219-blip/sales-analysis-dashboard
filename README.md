# Sales analysis dashboard

**All data is synthetic** (seeded generator, deliberate quality defects).

## Open it
Double-click `dashboard/sales_dashboard.html`. No server or internet needed.

## Rebuild
```
pip install -r requirements.txt
python src/generate_data.py   # skip when using real data
python src/clean_data.py
python src/run_sql.py
python src/build_dashboard.py
```

## Using your own data
Replace the five files in `data/raw/` with the same names and columns (see the `data/raw` headers).
The cleaning rules assume this project's defects, category list and discount levels; review them first.
The dashboard year buttons and subtitle assume 2024-2025; update them in `src/dashboard_template.html`.

## Folders
`data/` raw and clean CSVs · `src/` Python · `sql/` queries · `outputs/` aggregates and quality log ·
`dashboard/` HTML · `powerbi/` build kit · `docs/` project plan

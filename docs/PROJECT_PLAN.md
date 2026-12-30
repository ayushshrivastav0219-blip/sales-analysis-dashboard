# Project plan: sales analysis dashboard

## Charter
- **Objective:** show eCommerce sales performance for Jan 2024 to Dec 2025 and where to grow.
- **Users:** head of sales, category managers, regional managers, marketing.
- **In scope:** cleaning, aggregation, interactive dashboard, insights, Power BI build kit.
- **Out of scope:** forecasting, live data feeds, marketing attribution, shipping and return costs.

## Requirements traceability
| Brief task | Deliverable | Acceptance check |
|---|---|---|
| Data cleaning | `src/clean_data.py`, `outputs/data_quality_log.csv` | Unique keys, no orphans, order totals match payments |
| Aggregation | `sql/analysis.sql`, `outputs/*.csv` | Totals, averages, order counts by region, category, month |
| Visualisations | Dashboard: line, bars, top-10 table, scatter | All four present |
| Interactive dashboard | `dashboard/sales_dashboard.html` | Filters by period, region, category, segment |
| Insights | Insights and recommendations doc | Each action has a reason and a success measure |

## Suggested rollout on real data (estimate, one analyst)
| Phase | Working days | Exit gate |
|---|---|---|
| Discovery and KPI sign-off | 2 | Definitions of sales, order, segment agreed |
| Data access and profiling | 2 | Source tables mapped to the schema below |
| Cleaning and modelling | 3 | Totals reconcile to finance |
| Dashboard build | 3 | Stakeholder walkthrough |
| User testing and handover | 2 | Sign-off, refresh owner named |

## Risks
| Risk | Response |
|---|---|
| Real data has different columns or defects | Profile first; the script stops on failed integrity checks |
| "Sales" means different things to different teams | Agree the definition at kickoff |
| Sample findings mistaken for real ones | Sample label on dashboard and report |
| Customer data is personal data | Use IDs only, restrict access to published dashboards |

## Data dictionary (`data/clean`)
| Table | Key | Main columns |
|---|---|---|
| customers | customer_id | region, state, signup_date, segment |
| products | product_id | product_name, category, list_price, unit_cost |
| orders | order_id | customer_id, order_date, region, status |
| order_items | order_item_id | order_id, product_id, quantity, unit_price, discount |
| transactions | transaction_id | order_id, payment_method, amount |
| sales_fact | order_item_id | order line with order and product fields, segment, gross_sales, net_sales, cost, profit |

Segments rank buyers by two-year completed spend: VIP top 10%, High next 20%, Mid next 40%, Low bottom 30%.

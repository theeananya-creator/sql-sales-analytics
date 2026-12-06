# SQL-Driven Sales Analytics & Reporting

End-to-end project: **SQL analysis → charts → self-contained HTML report.**
Built for the Week 5 task *Developing SQL-Driven Data Visualization and Reporting Solutions*.

## Business questions
| # | Question | SQL techniques |
|---|----------|----------------|
| 1 | How is revenue trending month over month? | CTE, JOIN, `LAG()` |
| 2 | Which products drive the most profit? | Multi-table JOIN, `RANK()` |
| 3 | Which region × category pairs perform best? | 4-table JOIN, GROUP BY |
| 4 | Who are the high-value customers? | CTEs, subquery, `NTILE()` |
| 5 | Do discounts hurt profit margin? | Aggregation, margin calculation |

## Project structure
```
sql/            # one .sql file per business question
src/
  generate_data.py   # builds data/retail.db (synthetic SQLite database)
  build_report.py    # runs the SQL, draws charts, writes reports/report.html
reports/
  report.html        # final report (open in any browser)
  charts/            # PNG charts
```

## Run it
```bash
pip install -r requirements.txt
python src/generate_data.py
python src/build_report.py
# open reports/report.html
```

## Schema
`customers` ← `orders` ← `order_items` → `products`

## Notes
- Data is synthetic (seeded, so results are reproducible) with a built-in summer sales dip.
- To use your own data, replace `generate_data.py` with a loader that creates the same four tables, or edit the SQL files.
- SQL is SQLite dialect (`strftime`). For PostgreSQL/MySQL swap in `DATE_TRUNC` / `DATE_FORMAT`.

## Possible extensions
Streamlit dashboard with filters, Power BI/Tableau connection to the DB, cohort/retention analysis.

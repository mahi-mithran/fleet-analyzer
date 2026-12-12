# Fleet Analyzer: Maintenance Work Order Analysis

City of Cincinnati fleet work orders, cleaned with Python, analyzed with SQL (SQLite)
charted with Matplotlib and summarised in Excel.

## Run in VS Code (one command)
1. Install Python 3.10+ and the VS Code Python extension.
2. File > Open Folder > `fleet_analyzer`.
3. Keep ONE data CSV in `data/`.
4. Terminal > New Terminal, then:

       python start.py

It installs packages, builds every output, opens `output/dashboard.html` and starts the
Streamlit app in your browser. Press Ctrl+C in the terminal to stop.

## Outputs (in `output/`)
- `dashboard.html`: self-contained web page with KPIs, bars, tables and charts
- `dashboard.png`: four charts on one page
- `fleet_report.xlsx`: summary formulas, clean data, blank SMR/tyre budget template
- `quality_checks.csv`: data checks, including the cost total mismatch
- one CSV per SQL query

See `RECOMMENDATIONS.md` for the Operations and Sales note.

## Limitations
- Cost columns are excluded: they are misaligned (see quality_checks.csv).
- Late PM counts only finished orders, so open overdue work is not included.
- A 5,000-row sample is not the full fleet; state which file you used.
- Data source: City of Cincinnati open data.

## Web app (`app.py`, Streamlit)
Filters (year, job type, location), SQL-driven tabs for overview, late preventive maintenance,
tyres and shops, vehicles, data quality, an SMR/tyre budget calculator and recommendations.

## Link to the Arval Asset Valuation Analyst role
| Task | Output file |
|---|---|
| Maintenance demand | demand_per_vehicle.csv, jobs_by_year.csv |
| Trends | monthly_demand.csv |
| Tyre-related workload | tire_shop_demand.csv |
| Operations questions | completion_days.csv, repeat_repairs_30_days.csv, pm_overdue.csv |
| Data quality | quality_checks.csv, data_quality.csv, unfinished_orders.csv |
| Interactive dashboard | app.py, dashboard.html |
| Excel and communication | fleet_report.xlsx, dashboard.png, RECOMMENDATIONS.md |

Not covered: cost budgets by vehicle model, electric vehicles and new brands.

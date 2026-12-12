"""Build output/dashboard.html: a self-contained page. Just double-click to open it."""
import base64
import html
from pathlib import Path

import pandas as pd

OUT = Path(__file__).parent / "output"
CSS = """
body{font-family:Arial,sans-serif;margin:0;background:#f4f6f8;color:#1f2933}
header{background:#12355b;color:#fff;padding:24px 40px}
header h1{margin:0 0 6px;font-size:26px} header p{margin:0;opacity:.85}
main{max-width:1100px;margin:24px auto;padding:0 20px}
.cards{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}
.card{background:#fff;border-radius:8px;padding:16px;box-shadow:0 1px 3px #0002}
.card b{display:block;font-size:28px;color:#12355b} .card span{font-size:13px;color:#52606d}
section{background:#fff;border-radius:8px;padding:20px;margin-top:18px;box-shadow:0 1px 3px #0002}
h2{margin-top:0;font-size:18px}
.bar{display:flex;align-items:center;margin:5px 0;font-size:13px}
.bar span:first-child{width:190px} .bar i{display:block;height:16px;background:#1b6ca8;border-radius:3px}
.bar em{margin-left:8px;font-style:normal}
table{border-collapse:collapse;width:100%;font-size:13px}
th,td{padding:6px 10px;border-bottom:1px solid #e4e7eb;text-align:left}
th{background:#f0f4f8} img{max-width:100%} .note{color:#52606d;font-size:13px}
@media(max-width:700px){.cards{grid-template-columns:1fr 1fr}}
"""


def bars(frame, label, value, suffix=""):
    top = frame[value].max() or 1
    rows = "".join(
        f'<div class="bar"><span>{html.escape(str(r[label]))}</span>'
        f'<i style="width:{300 * r[value] / top:.0f}px"></i><em>{r[value]}{suffix}</em></div>'
        for _, r in frame.iterrows())
    return rows


def table(frame):
    head = "".join(f"<th>{html.escape(c)}</th>" for c in frame.columns)
    body = "".join("<tr>" + "".join(f"<td>{html.escape(str(v))}</td>" for v in r) + "</tr>"
                   for r in frame.itertuples(index=False))
    return f"<table><tr>{head}</tr>{body}</table>"


def main():
    clean = pd.read_csv(OUT / "clean_work_orders.csv")
    pm = pd.read_csv(OUT / "pm_overdue.csv")
    loc = pd.read_csv(OUT / "late_pm_by_location.csv")
    jobs = pd.read_csv(OUT / "jobs_by_year.csv")
    yearly = jobs.groupby("year")["orders"].sum().reset_index()
    tire = pd.read_csv(OUT / "tire_shop_demand.csv").groupby("year")["orders"].sum().reset_index()
    quality = pd.read_csv(OUT / "quality_checks.csv")
    top = pd.read_csv(OUT / "repeat_vehicles.csv").head(10)
    late_pct = round(100 * pm["late"].sum() / pm["finished_pm"].sum())
    repair = round(100 * (clean["job_type"] == "REPAIR").mean())
    png = base64.b64encode((OUT / "dashboard.png").read_bytes()).decode()
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>Fleet Analyzer</title><meta name="viewport" content="width=device-width,initial-scale=1">
<style>{CSS}</style></head><body>
<header><h1>Fleet Analyzer</h1>
<p>Maintenance, repairs and tyre workload: City of Cincinnati work orders (5,000-row sample)</p></header>
<main>
<div class="cards">
<div class="card"><b>{len(clean):,}</b><span>Clean work orders</span></div>
<div class="card"><b>{repair}%</b><span>Repairs (rest is preventive)</span></div>
<div class="card"><b>{late_pct}%</b><span>Finished PM jobs completed late</span></div>
<div class="card"><b>{clean['vehicle_id'].nunique():,}</b><span>Vehicles</span></div></div>
<section><h2>Orders by year</h2>{bars(yearly, "year", "orders")}
<p class="note">2013 and 2023 are part years; there is no 2014.</p></section>
<section><h2>Late preventive maintenance by location (30+ finished jobs)</h2>
{bars(loc, "location", "late_pct", "%")}
<p class="note">Ask Operations why: vehicle availability, parts or shop capacity? The data cannot say.</p></section>
<section><h2>Tire shop orders by year</h2>{bars(tire, "year", "orders")}
<p class="note">Tire shop orders are not necessarily tyre replacements.</p></section>
<section><h2>Vehicles with most repairs</h2>{table(top)}
<p class="note">Undercounted because this is a sample.</p></section>
<section><h2>Data quality and why cost is excluded</h2>{table(quality)}
<p class="note">Total cost matches labour + parts + commercial in about 1% of rows, so no cost
or budget figures are shown.</p></section>
<section><h2>Charts</h2><img alt="dashboard" src="data:image/png;base64,{png}"></section>
</main></body></html>"""
    (OUT / "dashboard.html").write_text(page, encoding="utf-8")
    print("Wrote output/dashboard.html")


if __name__ == "__main__":
    main()

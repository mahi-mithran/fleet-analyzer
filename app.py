"""Fleet Analyzer web app. Run with: streamlit run app.py"""
import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).parent
OUT = ROOT / "output"
st.set_page_config(page_title="Fleet Analyzer", layout="wide")


@st.cache_data
def load():
    df = pd.read_csv(OUT / "clean_work_orders.csv", dtype={"vehicle_id": str})
    df["year"] = df["created"].str[:4]
    return df


def sql(df, query, params=()):
    """Run a SQL query on the filtered data (table name: work_orders)."""
    con = sqlite3.connect(":memory:")
    df.to_sql("work_orders", con, index=False)
    result = pd.read_sql(query, con, params=params)
    con.close()
    return result


df = load()
st.title("Fleet Analyzer: maintenance, repairs and tyres")
st.caption("City of Cincinnati work orders (5,000-row sample). Built for an "
           "Asset Valuation Analyst (servicing, maintenance, repairs and tyres) portfolio.")

with st.sidebar:
    st.header("Filters")
    years = sorted(df["year"].unique())
    chosen_years = st.multiselect("Year", years, default=years)
    job_types = st.multiselect("Job type", ["PM", "REPAIR"], default=["PM", "REPAIR"])
    locations = sorted(df["location"].dropna().unique())
    chosen_locs = st.multiselect("Location", locations, default=locations)

view = df[df["year"].isin(chosen_years) & df["job_type"].isin(job_types)
          & df["location"].isin(chosen_locs)]
if view.empty:
    st.warning("No data for these filters.")
    st.stop()

tabs = st.tabs(["Overview", "Preventive maintenance", "Tyres and shops", "Vehicles",
                "Data quality and cost", "Budget calculator", "Recommendations"])

with tabs[0]:
    pm_done = view[(view.job_type == "PM") & view.finished.notna() & view.due.notna()]
    late_pct = 100 * (pm_done.finished > pm_done.due).mean() if len(pm_done) else float("nan")
    c = st.columns(4)
    c[0].metric("Work orders", f"{len(view):,}")
    c[1].metric("Repair share", f"{100 * (view.job_type == 'REPAIR').mean():.0f}%")
    c[2].metric("Late PM (finished jobs)", "n/a" if pd.isna(late_pct) else f"{late_pct:.0f}%")
    c[3].metric("Vehicles", f"{view.vehicle_id.nunique():,}")
    by_year = sql(view, """SELECT year, job_type, COUNT(*) AS orders
                           FROM work_orders GROUP BY year, job_type""")
    st.subheader("Orders by year and job type")
    st.bar_chart(by_year.pivot(index="year", columns="job_type", values="orders").fillna(0))
    st.caption("2013 and 2023 are part years and there is no 2014 in the file.")
    monthly = sql(view, """SELECT strftime('%Y-%m', created) AS month, COUNT(*) AS orders
                           FROM work_orders GROUP BY month ORDER BY month""")
    st.subheader("Monthly demand")
    st.line_chart(monthly.set_index("month"))

with tabs[1]:
    st.subheader("Finished PM jobs completed after the due date")
    pm = sql(view, """SELECT year, COUNT(*) AS finished_pm,
                      SUM(finished > due) AS late,
                      ROUND(100.0 * SUM(finished > due) / COUNT(*), 1) AS late_pct
                      FROM work_orders
                      WHERE job_type = 'PM' AND finished IS NOT NULL AND due IS NOT NULL
                      GROUP BY year ORDER BY year""")
    if pm.empty:
        st.info("Select job type PM to see this tab.")
    else:
        st.line_chart(pm.set_index("year")["late_pct"])
        left, right = st.columns(2)
        minimum = left.slider("Minimum finished PM jobs per location", 10, 100, 30)
        loc = sql(view, """SELECT location, COUNT(*) AS finished_pm,
                           ROUND(100.0 * SUM(finished > due) / COUNT(*), 1) AS late_pct
                           FROM work_orders
                           WHERE job_type = 'PM' AND finished IS NOT NULL AND due IS NOT NULL
                           GROUP BY location HAVING COUNT(*) >= ?
                           ORDER BY late_pct DESC""", (minimum,))
        right.dataframe(loc, hide_index=True, width="stretch")
        st.bar_chart(loc.set_index("location")["late_pct"])
        bands = sql(view, """SELECT CASE
                       WHEN julianday(finished) - julianday(due) <= 3 THEN '1-3 days'
                       WHEN julianday(finished) - julianday(due) <= 14 THEN '4-14 days'
                       ELSE 'over 14 days' END AS days_late, COUNT(*) AS orders
                       FROM work_orders WHERE job_type = 'PM' AND finished > due
                       GROUP BY days_late""")
        st.subheader("How late?")
        st.dataframe(bands, hide_index=True)
        st.info("Question for Operations: is lateness caused by vehicle availability, "
                "parts or shop capacity? This data cannot say.")

with tabs[2]:
    st.subheader("Tire shop workload")
    tire = sql(view, """SELECT year, COUNT(*) AS orders,
                        ROUND(AVG(CASE WHEN finished IS NOT NULL
                              THEN julianday(finished) - julianday(created) END), 1)
                              AS avg_days_to_finish
                        FROM work_orders WHERE location = 'TIRE SHOP'
                        GROUP BY year ORDER BY year""")
    if tire.empty:
        st.info("No tire shop orders for these filters.")
    else:
        st.bar_chart(tire.set_index("year")["orders"])
        st.dataframe(tire, hide_index=True)
    st.caption("Tire shop orders are not necessarily tyre replacements. A tyre job code "
               "or repair reason field would be needed.")
    st.subheader("Average days to finish, by location")
    days = sql(view, """SELECT location, job_type, COUNT(*) AS finished_orders,
                        ROUND(AVG(julianday(finished) - julianday(created)), 1) AS avg_days
                        FROM work_orders WHERE finished IS NOT NULL
                        GROUP BY location, job_type HAVING COUNT(*) >= 20
                        ORDER BY avg_days DESC""")
    st.dataframe(days, hide_index=True, width="stretch")

with tabs[3]:
    st.subheader("Vehicles with the most repairs")
    top = sql(view, """SELECT vehicle_id, COUNT(*) AS orders,
                       SUM(job_type = 'REPAIR') AS repairs
                       FROM work_orders GROUP BY vehicle_id
                       ORDER BY repairs DESC, orders DESC LIMIT 20""")
    st.dataframe(top, hide_index=True, width="stretch")
    st.caption("In a 5,000-row sample, per-vehicle counts are undercounted.")
    rep = sql(view, """WITH r AS (SELECT location, created, LAG(created) OVER
                       (PARTITION BY vehicle_id ORDER BY created) AS previous
                       FROM work_orders WHERE job_type = 'REPAIR')
                       SELECT location, COUNT(*) AS repairs,
                       SUM(julianday(created) - julianday(previous) <= 30) AS repeat_within_30_days
                       FROM r GROUP BY location ORDER BY repeat_within_30_days DESC""")
    st.subheader("Repeat repairs within 30 days (possible quality issue)")
    st.dataframe(rep, hide_index=True, width="stretch")

with tabs[4]:
    st.subheader("Why cost columns are excluded")
    qc = OUT / "quality_checks.csv"
    if qc.exists():
        st.dataframe(pd.read_csv(qc), hide_index=True)
    st.write("Total cost equals labour + parts + commercial cost in only about 1% of rows, "
             "and the cost columns shift position between rows. Any average cost or budget "
             "built on them would be unreliable, so none is reported.")
    st.subheader("Missing and unfinished")
    st.dataframe(sql(view, """SELECT year, COUNT(*) AS orders,
                              SUM(finished IS NULL) AS missing_finish_date,
                              SUM(due IS NULL) AS missing_due_date
                              FROM work_orders GROUP BY year ORDER BY year"""),
                 hide_index=True)
    st.subheader("Data needed before budgeting")
    st.markdown("- Cost columns that reconcile\n- Vehicle make, model and fuel type\n"
                "- A tyre job code or repair reason\n- Odometer reading at each visit")

with tabs[5]:
    st.subheader("SMR and tyre budget calculator")
    st.caption("Budget per vehicle = events per vehicle per year x cost per event x lease "
               "years. Costs are your inputs, not data from this file.")
    typical = sql(view, """SELECT job_type, ROUND(1.0 * COUNT(*) / COUNT(DISTINCT vehicle_id)
                           / COUNT(DISTINCT year), 2) AS events FROM work_orders
                           GROUP BY job_type""")
    default_events = {r.job_type: r.events for r in typical.itertuples()}
    years_lease = st.slider("Lease length (years)", 1, 6, 3)
    rows = []
    for item, key in [("Servicing (PM)", "PM"), ("Repairs", "REPAIR")]:
        a, b = st.columns(2)
        ev = a.number_input(f"{item}: events per vehicle per year",
                            0.0, 20.0, float(default_events.get(key, 1.0)), 0.1)
        cost = b.number_input(f"{item}: cost per event", 0.0, 10000.0, 0.0, 10.0)
        rows.append((item, ev, cost, ev * cost * years_lease))
    a, b = st.columns(2)
    tev = a.number_input("Tyres: replacements per vehicle per year", 0.0, 5.0, 0.0, 0.1)
    tco = b.number_input("Tyres: cost per replacement", 0.0, 5000.0, 0.0, 10.0)
    rows.append(("Tyres", tev, tco, tev * tco * years_lease))
    budget = pd.DataFrame(rows, columns=["Item", "Events/yr", "Cost/event", "Lease total"])
    st.dataframe(budget, hide_index=True)
    st.metric("Budget per vehicle over the lease", f"{budget['Lease total'].sum():,.2f}")
    st.caption("Event counts start from this sample. Enter costs from reliable sources.")

with tabs[6]:
    note = ROOT / "RECOMMENDATIONS.md"
    st.markdown(note.read_text() if note.exists() else "No note found.")

"""Draw a one-page dashboard (PNG) from the query results."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

OUT = Path(__file__).parent / "output"


def read(name):
    return pd.read_csv(OUT / f"{name}.csv")


def main():
    fig, ax = plt.subplots(2, 2, figsize=(14, 9))

    jobs = read("jobs_by_year").pivot(index="year", columns="job_type", values="orders")
    jobs.plot.bar(stacked=True, ax=ax[0, 0], rot=0, color=["#1b6ca8", "#f28e2b"])
    ax[0, 0].set_title("Work orders by year and type")
    ax[0, 0].set_xlabel("Year (2013 and 2023 are part years; no 2014)")
    ax[0, 0].legend(title="")

    pm = read("pm_overdue")
    ax[0, 1].plot(pm["year"].astype(str), pm["late_pct"], marker="o", color="#c0392b")
    ax[0, 1].set_title("Finished PM jobs completed after due date (%)")
    ax[0, 1].set_ylim(0, 60)

    loc = read("late_pm_by_location").iloc[::-1]
    ax[1, 0].barh(loc["location"], loc["late_pct"], color="#1b6ca8")
    ax[1, 0].set_title("Late PM (%) by location, 30+ finished jobs")

    tyre = read("tire_shop_demand").groupby("year")["orders"].sum()
    ax[1, 1].bar(tyre.index.astype(str), tyre.values, color="#59a14f")
    ax[1, 1].set_title("Tire shop orders by year (not all are tyre changes)")

    fig.suptitle("Fleet maintenance overview: City of Cincinnati sample", fontsize=15)
    fig.tight_layout()
    fig.savefig(OUT / "dashboard.png", dpi=130)


if __name__ == "__main__":
    main()

"""Step 1: clean the raw work order CSV and load it into SQLite."""
import sqlite3
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).parent
# Only columns that line up correctly. Cost columns are left out on purpose.
COLUMNS = ["UNIQUE_WORK_ORDER_NO", "CREATE_DATE", "LOC_WORK_ORDER_LOC_NAME",
           "JOB_TYPE", "EQ_EQUIP_NO", "WORK_ORDER_STATUS",
           "DATETIME_FINISHED", "DATETIME_DUE"]


def main():
    files = sorted((ROOT / "data").glob("*.csv"))
    if len(files) != 1:
        sys.exit("Put exactly one CSV file in the data folder.")
    raw = pd.read_csv(files[0], dtype=str, encoding="utf-8-sig")
    raw.columns = raw.columns.str.strip().str.upper()
    missing = [c for c in COLUMNS if c not in raw.columns]
    if missing:
        sys.exit(f"Missing columns: {missing}")

    df = raw[COLUMNS].dropna(how="all").copy()
    df.columns = ["order_id", "created", "location", "job_type",
                  "vehicle_id", "status", "finished", "due"]
    for col in ["order_id", "location", "job_type", "vehicle_id", "status"]:
        df[col] = df[col].str.strip().str.upper()
    for col in ["created", "finished", "due"]:
        dates = pd.to_datetime(df[col], format="mixed", errors="coerce")
        df[col] = dates.dt.strftime("%Y-%m-%d")

    before = len(df)
    df = df[df["job_type"].isin(["PM", "REPAIR"])]
    df = df.dropna(subset=["order_id", "created", "vehicle_id"])
    df = df.drop_duplicates(subset="order_id")
    bad_dates = df["finished"].notna() & (df["finished"] < df["created"])
    df = df[~bad_dates]
    if df.empty:
        sys.exit("No valid rows. Check the CSV columns and values.")

    print(f"Rows in file: {len(raw)}")
    print(f"Empty rows removed: {len(raw) - before}")
    print(f"Invalid or duplicate rows removed: {before - len(df)}")
    print(f"Clean rows: {len(df)}")

    df.to_csv(ROOT / "output" / "clean_work_orders.csv", index=False)
    con = sqlite3.connect(ROOT / "output" / "fleet.db")
    df.to_sql("work_orders", con, if_exists="replace", index=False)
    con.close()


if __name__ == "__main__":
    (ROOT / "output").mkdir(exist_ok=True)
    main()

"""Governance checks on the raw file, including why cost columns are left out."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).parent


def main():
    files = sorted((ROOT / "data").glob("*.csv"))
    raw = pd.read_csv(files[0], dtype=str, encoding="utf-8-sig")
    raw.columns = raw.columns.str.strip().str.upper()

    def num(col):
        return pd.to_numeric(raw[col].str.replace(",", ""), errors="coerce")

    parts_sum = num("LABOR_COST") + num("PARTS_COST") + num("COMML_COST")
    total_ok = (num("TOTAL_COST") - parts_sum).abs() < 1
    created = pd.to_datetime(raw["CREATE_DATE"], format="mixed", errors="coerce")
    due = pd.to_datetime(raw["DATETIME_DUE"], format="mixed", errors="coerce")
    checks = [
        ("Rows in file", len(raw)),
        ("Duplicate order numbers", int(raw["UNIQUE_WORK_ORDER_NO"].duplicated().sum())),
        ("Missing finish date", int(raw["DATETIME_FINISHED"].isna().sum())),
        ("Due date before create date", int((due < created).sum())),
        ("Rows where total cost = labour + parts + commercial (%)",
         round(100 * total_ok.mean(), 1)),
    ]
    out = pd.DataFrame(checks, columns=["check", "result"], dtype=object)
    out.to_csv(ROOT / "output" / "quality_checks.csv", index=False)
    print(out.to_string(index=False))


if __name__ == "__main__":
    (ROOT / "output").mkdir(exist_ok=True)
    main()

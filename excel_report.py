"""Build an Excel report: live summary formulas and a blank SMR/tyre budget template."""
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

OUT = Path(__file__).parent / "output"
BOLD = Font(name="Arial", bold=True)
NORMAL = Font(name="Arial")
INPUT = PatternFill("solid", fgColor="FFFF00")


def style(ws, widths):
    for row in ws.iter_rows():
        for cell in row:
            cell.font = BOLD if cell.row == 1 else NORMAL
    for letter, width in widths.items():
        ws.column_dimensions[letter].width = width


def main():
    df = pd.read_csv(OUT / "clean_work_orders.csv", dtype={"vehicle_id": str},
                     parse_dates=["created", "finished", "due"])
    wb = Workbook()
    summary = wb.active
    summary.title = "Summary"
    data = wb.create_sheet("Data")
    data.append(list(df.columns) + ["late_pm"])
    for i, row in enumerate(df.itertuples(index=False), start=2):
        values = [None if pd.isna(v) else v for v in row]
        data.append(values + [f'=IF(AND(D{i}="PM",G{i}<>"",H{i}<>""),--(G{i}>H{i}),"")'])
        for col in "BGH":
            data[f"{col}{i}"].number_format = "yyyy-mm-dd"
    style(data, {c: 18 for c in "ABCDEFGHI"})
    data.freeze_panes = "A2"

    n = len(df) + 1
    rows = [
        ("Measure", "Value"),
        ("Work orders", f"=COUNTA(Data!A2:A{n})"),
        ("Repair share", f'=COUNTIF(Data!D2:D{n},"REPAIR")/B2'),
        ("PM share", f'=COUNTIF(Data!D2:D{n},"PM")/B2'),
        ("Finished PM jobs with a due date", f"=COUNT(Data!I2:I{n})"),
        ("Late PM share", f"=SUM(Data!I2:I{n})/B5"),
        ("Tire shop orders", f'=COUNTIF(Data!C2:C{n},"TIRE SHOP")'),
        ("Unfinished orders", f'=B2-COUNT(Data!G2:G{n})'),
    ]
    for r in rows:
        summary.append(r)
    for cell in ("B3", "B4", "B6"):
        summary[cell].number_format = "0.0%"
    style(summary, {"A": 36, "B": 14})

    budget = wb.create_sheet("Budget template")
    budget.append(["Vehicle model", "Cost item", "Events per vehicle per year",
                   "Cost per event", "Lease years", "Budget per vehicle"])
    for i, item in enumerate(["Servicing", "Repairs", "Tyres"] * 3, start=2):
        budget.append(["", item, None, None, None,
                       f'=IF(COUNT(C{i}:E{i})=3,C{i}*D{i}*E{i},"")'])
        for col in "ACDE":
            budget[f"{col}{i}"].fill = INPUT
        budget[f"D{i}"].number_format = "#,##0.00"
        budget[f"F{i}"].number_format = "#,##0.00"
    budget.append([])
    budget.append(["Fill the yellow cells from reliable data. This project's data has no "
                   "vehicle model or usable cost, so they are blank."])
    budget.append(["Example of format only (not real data): 1.5 events x 200 per event "
                   "x 3 years = 900."])
    style(budget, {"A": 20, "B": 14, "C": 28, "D": 16, "E": 13, "F": 20})
    for cell in budget[1]:
        cell.alignment = Alignment(wrap_text=True)
    wb.save(OUT / "fleet_report.xlsx")


if __name__ == "__main__":
    main()

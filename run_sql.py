"""Step 2: run each query in analysis.sql and save the results as CSV."""
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).parent
con = sqlite3.connect(ROOT / "output" / "fleet.db")
for block in (ROOT / "analysis.sql").read_text().split("-- name:")[1:]:
    name, query = block.split("\n", 1)
    result = pd.read_sql(query, con)
    result.to_csv(ROOT / "output" / f"{name.strip()}.csv", index=False)
    print(f"\n{name.strip()}\n{result.head(8).to_string(index=False)}")
con.close()

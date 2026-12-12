"""Run the whole workflow with one command: python run_all.py"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent
for script in ["quality_checks.py", "clean.py", "run_sql.py", "dashboard.py",
               "excel_report.py", "build_html.py"]:
    print(f"\n--- {script} ---", flush=True)
    subprocess.run([sys.executable, str(ROOT / script)], check=True)

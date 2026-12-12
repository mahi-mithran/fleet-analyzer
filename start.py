"""One command for everything: python start.py
Installs packages, builds all outputs, opens dashboard.html and starts the web app."""
import subprocess
import sys
import webbrowser
from pathlib import Path

ROOT = Path(__file__).parent


def run(*args):
    subprocess.run([sys.executable, *args], check=True, cwd=ROOT)


def main():
    print("Step 1/4: installing packages")
    run("-m", "pip", "install", "-q", "-r", "requirements.txt")
    print("Step 2/4: cleaning data, SQL, charts, Excel and HTML")
    run("run_all.py")
    print("Step 3/4: opening output/dashboard.html")
    webbrowser.open((ROOT / "output" / "dashboard.html").as_uri())
    print("Step 4/4: starting the web app (press Ctrl+C to stop)")
    try:
        run("-m", "streamlit", "run", "app.py", "--browser.gatherUsageStats", "false")
    except KeyboardInterrupt:
        print("Stopped.")


if __name__ == "__main__":
    main()

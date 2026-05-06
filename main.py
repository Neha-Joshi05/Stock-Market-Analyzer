"""
main.py
Run entire Stock Market Analyzer in one command:
    python main.py
"""
import os, sys, subprocess
from datetime import datetime, timedelta

sys.path.append(os.path.join(os.path.dirname(__file__), "src"))

def step(msg):
    print(f"\n{'='*55}")
    print(f"  {msg}")
    print(f"{'='*55}")

def run(label, func):
    step(label)
    try:
        func()
        print(f"✅ Done: {label}")
    except Exception as e:
        print(f"❌ Failed: {label} → {e}")

def launch():
    step("Launching StockAI Dashboard...")
    print("  Opening at → http://localhost:8501")
    print("  Press Ctrl+C to stop\n")
    subprocess.run([
        sys.executable, "-m", "streamlit", "run",
        "app/dashboard.py",
        "--server.headless", "false"
    ])

if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════╗
║   📈 StockAI — Stock Market Analyzer             ║
║   Cyberpunk Trading Dashboard                    ║
╚══════════════════════════════════════════════════╝
    """)

    from fetch_data import fetch_multiple, DEFAULT_STOCKS

    start = (datetime.now() - timedelta(days=365)).strftime("%Y-%m-%d")
    end   = datetime.now().strftime("%Y-%m-%d")

    # Check if data already exists
    data_exists = all(
        os.path.exists(f"data/{t}_data.csv")
        for t in DEFAULT_STOCKS
    )

    if data_exists:
        print("⚡ Stock data already exists. Skipping fetch.")
        print("   Delete data/ folder to re-fetch.\n")
    else:
        def fetch():
            fetch_multiple(DEFAULT_STOCKS, start, end)

        def analyze():
            from analysis import analyze_portfolio, generate_report
            analyze_portfolio(DEFAULT_STOCKS)
            generate_report(DEFAULT_STOCKS)

        run("Step 1 — Fetching Stock Data",    fetch)
        run("Step 2 — Running Analysis",       analyze)

    launch()
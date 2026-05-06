"""
fetch_data.py
Fetches historical stock data using yfinance
Supports single stock and multiple stocks
"""
import os
import pandas as pd
import yfinance as yf
from datetime import datetime, timedelta

# ── Default stocks ────────────────────────────────────────────────────────────
DEFAULT_STOCKS = ["AAPL", "GOOGL", "MSFT", "TSLA", "AMZN"]

DEFAULT_START  = (datetime.now() - timedelta(days=365)).strftime("%Y-%m-%d")
DEFAULT_END    = datetime.now().strftime("%Y-%m-%d")


def fetch_stock(
    ticker: str,
    start:  str = DEFAULT_START,
    end:    str = DEFAULT_END,
    save:   bool = True
) -> pd.DataFrame:
    """
    Fetch historical OHLCV data for a single stock ticker.
    """
    print(f"📡 Fetching {ticker} from {start} to {end}...")
    try:
        df = yf.download(ticker, start=start, end=end, progress=False)

        if df.empty:
            print(f"❌ No data found for {ticker}")
            return pd.DataFrame()

        # Flatten multi-level columns if present
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        df = df.reset_index()
        df.columns = [c.strip() for c in df.columns]
        df["Ticker"] = ticker

        if save:
            os.makedirs("data", exist_ok=True)
            path = f"data/{ticker}_data.csv"
            df.to_csv(path, index=False)
            print(f"✅ Saved → {path} ({len(df)} rows)")

        return df

    except Exception as e:
        print(f"❌ Error fetching {ticker}: {e}")
        return pd.DataFrame()


def fetch_multiple(
    tickers: list = DEFAULT_STOCKS,
    start:   str  = DEFAULT_START,
    end:     str  = DEFAULT_END,
) -> dict:
    """
    Fetch data for multiple stocks.
    Returns a dict: {ticker: DataFrame}
    """
    results = {}
    for ticker in tickers:
        df = fetch_stock(ticker, start, end, save=True)
        if not df.empty:
            results[ticker] = df

    print(f"\n✅ Fetched {len(results)}/{len(tickers)} stocks successfully")
    return results


def load_stock(ticker: str) -> pd.DataFrame:
    """
    Load stock data from saved CSV.
    Auto-fetches if not found.
    """
    path = f"data/{ticker}_data.csv"
    if os.path.exists(path):
        df = pd.read_csv(path, parse_dates=["Date"])
        print(f"📂 Loaded {ticker} from cache ({len(df)} rows)")
        return df
    else:
        print(f"🔄 Cache not found. Fetching {ticker}...")
        return fetch_stock(ticker)


def get_stock_info(ticker: str) -> dict:
    """
    Get company info for a stock ticker.
    """
    try:
        info = yf.Ticker(ticker).info
        return {
            "name":        info.get("longName",          ticker),
            "sector":      info.get("sector",            "N/A"),
            "industry":    info.get("industry",          "N/A"),
            "country":     info.get("country",           "N/A"),
            "market_cap":  info.get("marketCap",         0),
            "pe_ratio":    info.get("trailingPE",        0),
            "52w_high":    info.get("fiftyTwoWeekHigh",  0),
            "52w_low":     info.get("fiftyTwoWeekLow",   0),
            "avg_volume":  info.get("averageVolume",     0),
            "currency":    info.get("currency",          "USD"),
        }
    except:
        return {"name": ticker}


if __name__ == "__main__":
    # Fetch all default stocks
    data = fetch_multiple(DEFAULT_STOCKS)
    print(f"\nStocks ready: {list(data.keys())}")

    # Show sample
    for ticker, df in list(data.items())[:2]:
        print(f"\n{ticker}:")
        print(df[["Date", "Open", "High", "Low",
                   "Close", "Volume"]].tail(3))
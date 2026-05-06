"""
indicators.py
Calculates technical indicators for stock analysis
MA, EMA, RSI, MACD, Bollinger Bands, Volume Analysis
"""
import pandas as pd
import numpy as np


def add_moving_averages(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["MA_20"]  = df["Close"].rolling(window=20).mean()
    df["MA_50"]  = df["Close"].rolling(window=50).mean()
    df["MA_200"] = df["Close"].rolling(window=200).mean()
    df["EMA_12"] = df["Close"].ewm(span=12, adjust=False).mean()
    df["EMA_26"] = df["Close"].ewm(span=26, adjust=False).mean()
    return df


def add_rsi(df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
    df = df.copy()
    delta  = df["Close"].diff()
    gain   = delta.clip(lower=0)
    loss   = -delta.clip(upper=0)
    avg_g  = gain.rolling(window=period).mean()
    avg_l  = loss.rolling(window=period).mean()
    rs     = avg_g / (avg_l + 1e-10)
    df["RSI"] = 100 - (100 / (1 + rs))
    return df


def add_macd(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    ema12       = df["Close"].ewm(span=12, adjust=False).mean()
    ema26       = df["Close"].ewm(span=26, adjust=False).mean()
    df["MACD"]          = ema12 - ema26
    df["MACD_Signal"]   = df["MACD"].ewm(span=9, adjust=False).mean()
    df["MACD_Histogram"]= df["MACD"] - df["MACD_Signal"]
    return df


def add_bollinger_bands(
    df: pd.DataFrame,
    period: int = 20,
    std: float  = 2.0
) -> pd.DataFrame:
    df = df.copy()
    df["BB_Mid"]   = df["Close"].rolling(window=period).mean()
    bb_std         = df["Close"].rolling(window=period).std()
    df["BB_Upper"] = df["BB_Mid"] + std * bb_std
    df["BB_Lower"] = df["BB_Mid"] - std * bb_std
    df["BB_Width"] = df["BB_Upper"] - df["BB_Lower"]
    return df


def add_returns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["Daily_Return"]   = df["Close"].pct_change() * 100
    df["Cum_Return"]     = (1 + df["Close"].pct_change()).cumprod() - 1
    df["Log_Return"]     = np.log(df["Close"] / df["Close"].shift(1))
    df["Volatility_20"]  = df["Daily_Return"].rolling(20).std()
    return df


def add_signals(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["Signal"] = "HOLD"

    # Buy signal: MA20 crosses above MA50 + RSI < 70
    buy_cond = (
        (df["MA_20"] > df["MA_50"]) &
        (df["MA_20"].shift(1) <= df["MA_50"].shift(1)) &
        (df["RSI"] < 70)
    )

    # Sell signal: MA20 crosses below MA50 + RSI > 30
    sell_cond = (
        (df["MA_20"] < df["MA_50"]) &
        (df["MA_20"].shift(1) >= df["MA_50"].shift(1)) &
        (df["RSI"] > 30)
    )

    df.loc[buy_cond,  "Signal"] = "BUY"
    df.loc[sell_cond, "Signal"] = "SELL"
    return df


def add_support_resistance(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["Support"]    = df["Low"].rolling(20).min()
    df["Resistance"] = df["High"].rolling(20).max()
    return df


def add_all_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """
    Apply all indicators in one call.
    """
    df = add_moving_averages(df)
    df = add_rsi(df)
    df = add_macd(df)
    df = add_bollinger_bands(df)
    df = add_returns(df)
    df = add_signals(df)
    df = add_support_resistance(df)
    df = df.dropna(subset=["MA_20"]).reset_index(drop=True)
    return df


def get_summary(df: pd.DataFrame, ticker: str) -> dict:
    """
    Get key stats summary for a stock.
    """
    latest   = df.iloc[-1]
    prev     = df.iloc[-2]
    change   = latest["Close"] - prev["Close"]
    change_p = (change / prev["Close"]) * 100

    return {
        "ticker":       ticker,
        "latest_close": round(float(latest["Close"]), 2),
        "change":       round(float(change), 2),
        "change_pct":   round(float(change_p), 2),
        "ma_20":        round(float(latest["MA_20"]), 2),
        "ma_50":        round(float(latest["MA_50"]), 2),
        "rsi":          round(float(latest["RSI"]), 2),
        "macd":         round(float(latest["MACD"]), 4),
        "signal":       latest["Signal"],
        "high_52w":     round(float(df["High"].max()), 2),
        "low_52w":      round(float(df["Low"].min()), 2),
        "avg_volume":   int(df["Volume"].mean()),
        "volatility":   round(float(df["Volatility_20"].iloc[-1]), 2),
        "total_return": round(float(df["Cum_Return"].iloc[-1] * 100), 2),
        "bb_upper":     round(float(latest["BB_Upper"]), 2),
        "bb_lower":     round(float(latest["BB_Lower"]), 2),
    }


if __name__ == "__main__":
    import sys, os
    sys.path.append(os.path.dirname(__file__))
    from fetch_data import load_stock

    for ticker in ["AAPL", "TSLA"]:
        df      = load_stock(ticker)
        df      = add_all_indicators(df)
        summary = get_summary(df, ticker)

        print(f"\n{'='*50}")
        print(f"  {ticker} ANALYSIS SUMMARY")
        print(f"{'='*50}")
        for k, v in summary.items():
            print(f"  {k:<20} : {v}")
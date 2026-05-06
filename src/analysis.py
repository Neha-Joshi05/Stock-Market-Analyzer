"""
analysis.py
Portfolio analysis, risk metrics, stock comparison
and report generation
"""
import os
import json
import pandas as pd
import numpy as np
from datetime import datetime

import sys
sys.path.append(os.path.dirname(__file__))
from fetch_data import load_stock, get_stock_info
from indicators import add_all_indicators, get_summary


# ── Risk Metrics ──────────────────────────────────────────────────────────────
def compute_risk_metrics(df: pd.DataFrame) -> dict:
    returns = df["Daily_Return"].dropna() / 100

    # Sharpe Ratio (risk-free rate = 2%)
    rf_daily    = 0.02 / 252
    excess      = returns - rf_daily
    sharpe      = round(float(excess.mean() / (excess.std() + 1e-10) * np.sqrt(252)), 2)

    # Max Drawdown
    cum         = (1 + returns).cumprod()
    rolling_max = cum.cummax()
    drawdown    = (cum - rolling_max) / rolling_max
    max_dd      = round(float(drawdown.min() * 100), 2)

    # Value at Risk (95% confidence)
    var_95      = round(float(np.percentile(returns, 5) * 100), 2)

    # Beta (vs market — approx using volatility ratio)
    volatility  = round(float(returns.std() * np.sqrt(252) * 100), 2)

    # Win rate
    win_rate    = round(float((returns > 0).mean() * 100), 2)

    # Average gain vs loss
    avg_gain    = round(float(returns[returns > 0].mean() * 100), 2)
    avg_loss    = round(float(returns[returns < 0].mean() * 100), 2)

    return {
        "sharpe_ratio":  sharpe,
        "max_drawdown":  max_dd,
        "var_95":        var_95,
        "annual_vol":    volatility,
        "win_rate":      win_rate,
        "avg_gain":      avg_gain,
        "avg_loss":      avg_loss,
    }


# ── Trend Analysis ────────────────────────────────────────────────────────────
def get_trend(df: pd.DataFrame) -> str:
    latest = df.iloc[-1]
    if (latest["Close"] > latest["MA_20"] and
            latest["MA_20"] > latest["MA_50"]):
        return "📈 STRONG UPTREND"
    elif latest["Close"] > latest["MA_20"]:
        return "↗️  UPTREND"
    elif (latest["Close"] < latest["MA_20"] and
              latest["MA_20"] < latest["MA_50"]):
        return "📉 STRONG DOWNTREND"
    elif latest["Close"] < latest["MA_20"]:
        return "↘️  DOWNTREND"
    else:
        return "➡️  SIDEWAYS"


def get_rsi_status(rsi: float) -> str:
    if rsi >= 70:
        return "🔴 OVERBOUGHT"
    elif rsi <= 30:
        return "🟢 OVERSOLD"
    else:
        return "🟡 NEUTRAL"


def get_recommendation(summary: dict, risk: dict) -> str:
    score = 0
    if summary["signal"]     == "BUY":      score += 2
    if summary["rsi"]        < 70:          score += 1
    if summary["macd"]       > 0:           score += 1
    if summary["change_pct"] > 0:           score += 1
    if risk["sharpe_ratio"]  > 1:           score += 1
    if risk["win_rate"]      > 50:          score += 1

    if score >= 5:   return "⚡ STRONG BUY"
    elif score >= 4: return "✅ BUY"
    elif score >= 3: return "🟡 HOLD"
    elif score >= 2: return "⚠️  WEAK SELL"
    else:            return "🔴 SELL"


# ── Full Stock Analysis ───────────────────────────────────────────────────────
def analyze_stock(ticker: str) -> dict:
    df      = load_stock(ticker)
    if df.empty:
        return {}

    df      = add_all_indicators(df)
    summary = get_summary(df, ticker)
    risk    = compute_risk_metrics(df)
    trend   = get_trend(df)
    info    = get_stock_info(ticker)

    result  = {
        "ticker":         ticker,
        "company":        info.get("name", ticker),
        "sector":         info.get("sector", "N/A"),
        "summary":        summary,
        "risk":           risk,
        "trend":          trend,
        "rsi_status":     get_rsi_status(summary["rsi"]),
        "recommendation": get_recommendation(summary, risk),
        "df":             df,
    }

    print(f"\n{'='*55}")
    print(f"  {ticker} — {info.get('name', ticker)}")
    print(f"{'='*55}")
    print(f"  Price      : ${summary['latest_close']}")
    print(f"  Change     : {summary['change_pct']}%")
    print(f"  Signal     : {summary['signal']}")
    print(f"  Trend      : {trend}")
    print(f"  RSI        : {summary['rsi']} {get_rsi_status(summary['rsi'])}")
    print(f"  Sharpe     : {risk['sharpe_ratio']}")
    print(f"  Max DD     : {risk['max_drawdown']}%")
    print(f"  Win Rate   : {risk['win_rate']}%")
    print(f"  Recommend  : {get_recommendation(summary, risk)}")
    print(f"{'='*55}")

    return result


# ── Portfolio Analysis ────────────────────────────────────────────────────────
def analyze_portfolio(tickers: list) -> pd.DataFrame:
    rows = []
    for ticker in tickers:
        result = analyze_stock(ticker)
        if result:
            rows.append({
                "Ticker":       ticker,
                "Company":      result["company"],
                "Price":        result["summary"]["latest_close"],
                "Change %":     result["summary"]["change_pct"],
                "Signal":       result["summary"]["signal"],
                "RSI":          result["summary"]["rsi"],
                "RSI Status":   result["rsi_status"],
                "Trend":        result["trend"],
                "Sharpe":       result["risk"]["sharpe_ratio"],
                "Max DD %":     result["risk"]["max_drawdown"],
                "Win Rate %":   result["risk"]["win_rate"],
                "Annual Vol %": result["risk"]["annual_vol"],
                "Total Ret %":  result["summary"]["total_return"],
                "Recommend":    result["recommendation"],
            })

    df = pd.DataFrame(rows)
    os.makedirs("outputs", exist_ok=True)
    df.to_csv("outputs/portfolio_analysis.csv", index=False)
    print(f"\n✅ Portfolio analysis saved → outputs/portfolio_analysis.csv")
    return df


# ── Report Generation ─────────────────────────────────────────────────────────
def generate_report(tickers: list) -> str:
    now    = datetime.now().strftime("%Y-%m-%d %H:%M")
    report = []
    report.append("=" * 60)
    report.append("   STOCK MARKET ANALYSIS REPORT")
    report.append(f"   Generated: {now}")
    report.append("=" * 60)

    for ticker in tickers:
        result = analyze_stock(ticker)
        if not result:
            continue
        s = result["summary"]
        r = result["risk"]

        report.append(f"\n{'─'*60}")
        report.append(f"  {ticker} — {result['company']}")
        report.append(f"{'─'*60}")
        report.append(f"  Sector         : {result['sector']}")
        report.append(f"  Latest Price   : ${s['latest_close']}")
        report.append(f"  Daily Change   : {s['change_pct']}%")
        report.append(f"  52W High       : ${s['high_52w']}")
        report.append(f"  52W Low        : ${s['low_52w']}")
        report.append(f"  MA 20          : ${s['ma_20']}")
        report.append(f"  MA 50          : ${s['ma_50']}")
        report.append(f"  RSI            : {s['rsi']} — {result['rsi_status']}")
        report.append(f"  MACD           : {s['macd']}")
        report.append(f"  Signal         : {s['signal']}")
        report.append(f"  Trend          : {result['trend']}")
        report.append(f"  Total Return   : {s['total_return']}%")
        report.append(f"  Sharpe Ratio   : {r['sharpe_ratio']}")
        report.append(f"  Max Drawdown   : {r['max_drawdown']}%")
        report.append(f"  Win Rate       : {r['win_rate']}%")
        report.append(f"  Annual Vol     : {r['annual_vol']}%")
        report.append(f"  VaR (95%)      : {r['var_95']}%")
        report.append(f"  Recommendation : {result['recommendation']}")

    report.append(f"\n{'='*60}")
    report.append("  END OF REPORT")
    report.append("=" * 60)

    text = "\n".join(report)
    os.makedirs("reports", exist_ok=True)
    path = f"reports/analysis_{datetime.now().strftime('%Y%m%d_%H%M')}.txt"
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)

    print(f"\n✅ Report saved → {path}")
    return text


if __name__ == "__main__":
    from fetch_data import DEFAULT_STOCKS

    print("📊 Running portfolio analysis...")
    df = analyze_portfolio(DEFAULT_STOCKS)

    print("\n📝 Generating report...")
    report = generate_report(DEFAULT_STOCKS)
    print(report)
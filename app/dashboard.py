"""
dashboard.py - Stock Market Analyzer
Cyberpunk Trading Dashboard
Run: streamlit run app/dashboard.py
"""
import os, sys
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import streamlit as st
from datetime import datetime, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(ROOT, "src"))
from fetch_data import fetch_stock, load_stock, get_stock_info, DEFAULT_STOCKS
from indicators import add_all_indicators, get_summary
from analysis import analyze_stock, analyze_portfolio, compute_risk_metrics

st.set_page_config(
    page_title="StockAI — Market Analyzer",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ══════════════════════════════════════════════════════════════════════════════
# CYBERPUNK CSS
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Rajdhani:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;600;700&family=Orbitron:wght@400;700;900&display=swap');

:root {
    --bg:      #050b1a;
    --bg2:     #080f22;
    --card:    rgba(0,255,136,0.04);
    --border:  rgba(0,255,136,0.15);
    --green:   #00ff88;
    --red:     #ff2d78;
    --cyan:    #00fff0;
    --gold:    #ffd700;
    --text:    #e0f0ff;
    --subtext: #4a7a9b;
    --glow:    0 0 20px rgba(0,255,136,0.3);
}
html, body, [class*="css"] {
    font-family: 'Rajdhani', sans-serif !important;
    background-color: var(--bg) !important;
    color: var(--text) !important;
}
.main {
    background-color: var(--bg) !important;
    background-image:
        linear-gradient(rgba(0,255,136,0.02) 1px, transparent 1px),
        linear-gradient(90deg, rgba(0,255,136,0.02) 1px, transparent 1px);
    background-size: 40px 40px !important;
}
.block-container { padding: 1.5rem 2.5rem !important; }
h1 {
    font-family: 'Orbitron', monospace !important;
    color: var(--green) !important;
    font-size: 2rem !important;
    font-weight: 900 !important;
    text-shadow: var(--glow) !important;
    letter-spacing: 3px !important;
}
h2, h3 {
    font-family: 'Rajdhani', sans-serif !important;
    color: var(--text) !important;
    letter-spacing: 2px !important;
}
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #050b1a, #080f22) !important;
    border-right: 1px solid var(--border) !important;
}
section[data-testid="stSidebar"] * { color: var(--text) !important; }
.glass-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.2rem 1.5rem;
    text-align: center;
    transition: all 0.3s ease;
    position: relative;
    overflow: hidden;
    margin-bottom: 0.5rem;
}
.glass-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg,
        transparent, var(--green), transparent);
}
.glass-card:hover {
    border-color: var(--green);
    box-shadow: var(--glow);
    transform: translateY(-3px);
}
.card-val {
    font-family: 'Orbitron', monospace;
    font-size: 1.6rem;
    font-weight: 700;
}
.card-lbl {
    font-size: 0.75rem;
    color: var(--subtext);
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-top: 0.2rem;
}
.ticker-card {
    background: rgba(0,255,136,0.03);
    border: 1px solid rgba(0,255,136,0.1);
    border-radius: 10px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.6rem;
    transition: all 0.3s;
    cursor: pointer;
}
.ticker-card:hover {
    border-color: var(--green);
    box-shadow: var(--glow);
}
.neon-divider {
    height: 1px;
    background: linear-gradient(90deg,
        transparent, var(--green), transparent);
    margin: 1.2rem 0;
}
.section-title {
    font-family: 'Orbitron', monospace;
    font-size: 0.8rem;
    color: var(--green);
    letter-spacing: 4px;
    text-transform: uppercase;
    margin-bottom: 1rem;
    opacity: 0.8;
}
.badge-buy {
    background: rgba(0,255,136,0.15);
    border: 1px solid #00ff88;
    color: #00ff88;
    border-radius: 999px;
    padding: 0.15rem 0.8rem;
    font-size: 0.75rem;
    font-family: 'JetBrains Mono', monospace;
}
.badge-sell {
    background: rgba(255,45,120,0.15);
    border: 1px solid #ff2d78;
    color: #ff2d78;
    border-radius: 999px;
    padding: 0.15rem 0.8rem;
    font-size: 0.75rem;
    font-family: 'JetBrains Mono', monospace;
}
.badge-hold {
    background: rgba(255,215,0,0.15);
    border: 1px solid #ffd700;
    color: #ffd700;
    border-radius: 999px;
    padding: 0.15rem 0.8rem;
    font-size: 0.75rem;
    font-family: 'JetBrains Mono', monospace;
}
.stButton > button {
    background: linear-gradient(135deg,
        rgba(0,255,136,0.15),
        rgba(0,255,136,0.05)) !important;
    border: 1px solid var(--green) !important;
    color: var(--green) !important;
    border-radius: 8px !important;
    font-family: 'Rajdhani', sans-serif !important;
    font-weight: 700 !important;
    letter-spacing: 2px !important;
    transition: all 0.3s !important;
}
.stButton > button:hover {
    background: rgba(0,255,136,0.2) !important;
    box-shadow: var(--glow) !important;
    transform: translateY(-2px) !important;
}
.stSelectbox > div, .stTextInput input {
    background: rgba(0,255,136,0.04) !important;
    border: 1px solid var(--border) !important;
    color: var(--text) !important;
    border-radius: 8px !important;
}
hr { border-color: var(--border) !important; }
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: var(--bg); }
::-webkit-scrollbar-thumb {
    background: var(--green); border-radius: 2px;
}
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# HELPERS
# ══════════════════════════════════════════════════════════════════════════════
PLOTBG = "rgba(0,0,0,0)"

def signal_badge(signal):
    if signal == "BUY":
        return '<span class="badge-buy">▲ BUY</span>'
    elif signal == "SELL":
        return '<span class="badge-sell">▼ SELL</span>'
    return '<span class="badge-hold">◆ HOLD</span>'

def pct_color(val):
    return "#00ff88" if val >= 0 else "#ff2d78"

def fmt_large(n):
    if n >= 1e12: return f"${n/1e12:.2f}T"
    if n >= 1e9:  return f"${n/1e9:.2f}B"
    if n >= 1e6:  return f"${n/1e6:.2f}M"
    return f"${n:,.0f}"

def plot_layout(title=""):
    return dict(
        paper_bgcolor=PLOTBG,
        plot_bgcolor=PLOTBG,
        font=dict(color="#8ab4cc", family="Rajdhani"),
        title=dict(
            text=title,
            font=dict(color="#00ff88", family="Orbitron", size=12)
        ),
        xaxis=dict(gridcolor="rgba(0,255,136,0.05)",
                   showgrid=True),
        yaxis=dict(gridcolor="rgba(0,255,136,0.05)",
                   showgrid=True),
        legend=dict(font=dict(color="#8ab4cc")),
        margin=dict(t=50, b=30, l=30, r=30),
    )


# ══════════════════════════════════════════════════════════════════════════════
# HEADER
# ══════════════════════════════════════════════════════════════════════════════
c1, c2 = st.columns([3, 1])
with c1:
    st.markdown("""
    <div style='padding:0.5rem 0'>
        <div style='font-family:Orbitron,monospace;font-size:0.7rem;
                    color:#4a7a9b;letter-spacing:5px;margin-bottom:0.3rem'>
            ◈ AI-POWERED FINANCIAL ANALYTICS
        </div>
        <h1 style='margin:0'>STOCK<span style='color:#ff2d78'>AI</span>
        <span style='color:#00fff0;font-size:1rem'> MARKET ANALYZER</span></h1>
        <div style='color:#4a7a9b;font-size:0.9rem;letter-spacing:2px;
                    font-family:JetBrains Mono,monospace'>
            REAL-TIME • TECHNICAL ANALYSIS • RISK METRICS • SIGNALS
        </div>
    </div>
    """, unsafe_allow_html=True)
with c2:
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(f"""
    <div style='text-align:right;font-family:JetBrains Mono,monospace;
                font-size:0.7rem;color:#4a7a9b;line-height:2'>
        <div style='color:#00ff88'>◈ MARKET OPEN</div>
        <div>{datetime.now().strftime('%Y-%m-%d %H:%M')}</div>
        <div>NYSE • NASDAQ</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown('<div class="neon-divider"></div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
    <div style='font-family:Orbitron,monospace;font-size:0.9rem;
                color:#00ff88;letter-spacing:3px;padding:0.5rem 0;
                text-shadow:0 0 15px rgba(0,255,136,0.5)'>
        ◈ CONTROL PANEL
    </div>
    """, unsafe_allow_html=True)

    page = st.radio("Navigation", [
        "🏠  MARKET OVERVIEW",
        "📈  STOCK ANALYSIS",
        "💼  PORTFOLIO",
        "⚡  SIGNALS",
        "📊  RISK METRICS",
    ], label_visibility="collapsed")

    st.markdown('<div class="neon-divider"></div>', unsafe_allow_html=True)
    st.markdown("""
    <div style='font-family:Orbitron,monospace;font-size:0.7rem;
                color:#4a7a9b;letter-spacing:3px'>◈ WATCHLIST</div>
    """, unsafe_allow_html=True)

    custom = st.text_input(
        "Add Ticker",
        placeholder="e.g. NVDA",
        label_visibility="collapsed"
    )

    watchlist = list(DEFAULT_STOCKS)
    if custom.strip():
        watchlist = [custom.strip().upper()] + watchlist

    selected_ticker = st.selectbox(
        "Select Stock", watchlist,
        label_visibility="collapsed"
    )

    st.markdown('<div class="neon-divider"></div>', unsafe_allow_html=True)
    period = st.select_slider(
        "Time Period",
        options=["1M", "3M", "6M", "1Y", "2Y"],
        value="1Y"
    )

    period_days = {
        "1M": 30, "3M": 90,
        "6M": 180, "1Y": 365, "2Y": 730
    }
    start_date = (
        datetime.now() - timedelta(days=period_days[period])
    ).strftime("%Y-%m-%d")
    end_date = datetime.now().strftime("%Y-%m-%d")

    if st.button("🔄  REFRESH DATA"):
        with st.spinner("Fetching live data..."):
            for t in watchlist:
                fetch_stock(t, start_date, end_date, save=True)
        st.success("✅ Data refreshed!")

    st.markdown('<div class="neon-divider"></div>', unsafe_allow_html=True)
    st.markdown("""
    <div style='font-family:JetBrains Mono,monospace;font-size:0.7rem;
                color:#4a7a9b;line-height:2.2'>
        <div style='color:#00ff88'>◈ INDICATORS</div>
        <div>MA  → 20 / 50 / 200</div>
        <div>RSI → 14 period</div>
        <div>MACD→ 12/26/9</div>
        <div>BB  → 20 / 2σ</div>
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# LOAD DATA
# ══════════════════════════════════════════════════════════════════════════════
@st.cache_data(ttl=300)
def get_data(ticker, start, end):
    df = fetch_stock(ticker, start, end, save=True)
    if df.empty:
        return pd.DataFrame()
    return add_all_indicators(df)

@st.cache_data(ttl=300)
def get_portfolio_data(tickers, start, end):
    results = {}
    for t in tickers:
        df = fetch_stock(t, start, end, save=True)
        if not df.empty:
            results[t] = add_all_indicators(df)
    return results


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 1 — MARKET OVERVIEW
# ══════════════════════════════════════════════════════════════════════════════
if "OVERVIEW" in page:
    st.markdown('<div class="section-title">◈ MARKET OVERVIEW</div>',
                unsafe_allow_html=True)

    port_data = get_portfolio_data(
        DEFAULT_STOCKS, start_date, end_date
    )

    # KPI row
    cols = st.columns(len(DEFAULT_STOCKS))
    for col, ticker in zip(cols, DEFAULT_STOCKS):
        if ticker not in port_data:
            continue
        df  = port_data[ticker]
        s   = get_summary(df, ticker)
        col_v = pct_color(s["change_pct"])
        with col:
            st.markdown(f"""
            <div class="glass-card">
                <div style='font-family:Orbitron,monospace;font-size:0.8rem;
                            color:#4a7a9b;letter-spacing:2px'>{ticker}</div>
                <div class="card-val" style='color:#e0f0ff;font-size:1.3rem'>
                    ${s['latest_close']}
                </div>
                <div style='color:{col_v};font-family:JetBrains Mono,monospace;
                            font-size:0.9rem'>
                    {"▲" if s["change_pct"]>=0 else "▼"}
                    {abs(s["change_pct"])}%
                </div>
                <div style='margin-top:0.3rem'>
                    {signal_badge(s["signal"])}
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown('<div class="neon-divider"></div>', unsafe_allow_html=True)

    # Multi-stock price chart
    st.markdown('<div class="section-title">◈ NORMALIZED PRICE COMPARISON</div>',
                unsafe_allow_html=True)

    COLORS = ["#00ff88","#00fff0","#ff2d78","#ffd700","#a855f7"]
    fig = go.Figure()
    for i, (ticker, df) in enumerate(port_data.items()):
        norm = df["Close"] / df["Close"].iloc[0] * 100
        fig.add_trace(go.Scatter(
            x=df["Date"], y=norm,
            name=ticker,
            line=dict(color=COLORS[i % len(COLORS)], width=2),
            hovertemplate=f"<b>{ticker}</b><br>%{{y:.1f}}<extra></extra>"
        ))

    fig.update_layout(
        **plot_layout("NORMALIZED PERFORMANCE (Base=100)"),
        height=400,
        hovermode="x unified"
    )
    st.plotly_chart(fig, use_container_width=True)

    # Volume comparison
    st.markdown('<div class="section-title">◈ VOLUME ANALYSIS</div>',
                unsafe_allow_html=True)
    fig2 = go.Figure()
    for i, (ticker, df) in enumerate(port_data.items()):
        fig2.add_trace(go.Bar(
            x=df["Date"].tail(60),
            y=df["Volume"].tail(60),
            name=ticker,
            marker_color=COLORS[i % len(COLORS)],
            opacity=0.7
        ))
    fig2.update_layout(
        **plot_layout("TRADING VOLUME (Last 60 Days)"),
        barmode="group",
        height=300
    )
    st.plotly_chart(fig2, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 2 — STOCK ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════
elif "STOCK ANALYSIS" in page:
    st.markdown(f'<div class="section-title">◈ {selected_ticker} DEEP ANALYSIS</div>',
                unsafe_allow_html=True)

    df = get_data(selected_ticker, start_date, end_date)
    if df.empty:
        st.error(f"❌ No data for {selected_ticker}")
    else:
        s    = get_summary(df, selected_ticker)
        risk = compute_risk_metrics(df)
        info = get_stock_info(selected_ticker)

        # KPI cards
        c1,c2,c3,c4,c5,c6 = st.columns(6)
        kpis = [
            (f"${s['latest_close']}", "PRICE",       "#e0f0ff"),
            (f"{s['change_pct']}%",   "DAY CHANGE",
             pct_color(s["change_pct"])),
            (f"{s['rsi']}", "RSI",                   "#00fff0"),
            (f"{s['total_return']}%", "TOTAL RETURN",
             pct_color(s["total_return"])),
            (f"{risk['sharpe_ratio']}","SHARPE",      "#ffd700"),
            (f"{risk['win_rate']}%",  "WIN RATE",     "#00ff88"),
        ]
        for col,(val,lbl,color) in zip([c1,c2,c3,c4,c5,c6], kpis):
            with col:
                st.markdown(f"""
                <div class="glass-card">
                    <div class="card-val" style='color:{color}'>{val}</div>
                    <div class="card-lbl">{lbl}</div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown('<div class="neon-divider"></div>', unsafe_allow_html=True)

        # Candlestick + MA chart
        st.markdown('<div class="section-title">◈ PRICE CHART + MOVING AVERAGES</div>',
                    unsafe_allow_html=True)

        fig = make_subplots(
            rows=3, cols=1,
            shared_xaxes=True,
            row_heights=[0.6, 0.2, 0.2],
            vertical_spacing=0.03
        )

        # Candlestick
        fig.add_trace(go.Candlestick(
            x=df["Date"],
            open=df["Open"], high=df["High"],
            low=df["Low"],   close=df["Close"],
            increasing_line_color="#00ff88",
            decreasing_line_color="#ff2d78",
            name="Price"
        ), row=1, col=1)

        # Moving averages
        for ma, color in [
            ("MA_20", "#00fff0"),
            ("MA_50", "#ffd700"),
            ("MA_200","#a855f7")
        ]:
            if ma in df.columns:
                fig.add_trace(go.Scatter(
                    x=df["Date"], y=df[ma],
                    name=ma, line=dict(color=color, width=1.5),
                    opacity=0.8
                ), row=1, col=1)

        # Bollinger Bands
        fig.add_trace(go.Scatter(
            x=df["Date"], y=df["BB_Upper"],
            name="BB Upper",
            line=dict(color="rgba(0,255,136,0.3)", width=1, dash="dot"),
            showlegend=False
        ), row=1, col=1)
        fig.add_trace(go.Scatter(
            x=df["Date"], y=df["BB_Lower"],
            name="BB Lower",
            fill="tonexty",
            fillcolor="rgba(0,255,136,0.03)",
            line=dict(color="rgba(0,255,136,0.3)", width=1, dash="dot"),
            showlegend=False
        ), row=1, col=1)

        # Volume
        colors = ["#00ff88" if c >= o else "#ff2d78"
                  for c, o in zip(df["Close"], df["Open"])]
        fig.add_trace(go.Bar(
            x=df["Date"], y=df["Volume"],
            marker_color=colors,
            name="Volume", opacity=0.7
        ), row=2, col=1)

        # RSI
        fig.add_trace(go.Scatter(
            x=df["Date"], y=df["RSI"],
            line=dict(color="#00fff0", width=1.5),
            name="RSI"
        ), row=3, col=1)
        fig.add_hline(y=70, line_dash="dot",
                      line_color="#ff2d78",
                      opacity=0.5, row=3, col=1)
        fig.add_hline(y=30, line_dash="dot",
                      line_color="#00ff88",
                      opacity=0.5, row=3, col=1)

        fig.update_layout(
            paper_bgcolor=PLOTBG,
            plot_bgcolor=PLOTBG,
            font=dict(color="#8ab4cc", family="Rajdhani"),
            xaxis_rangeslider_visible=False,
            height=700,
            legend=dict(
                font=dict(color="#8ab4cc"),
                orientation="h",
                y=1.02
            ),
            margin=dict(t=30, b=20),
        )
        for i in range(1, 4):
            fig.update_xaxes(
                gridcolor="rgba(0,255,136,0.05)",
                row=i, col=1
            )
            fig.update_yaxes(
                gridcolor="rgba(0,255,136,0.05)",
                row=i, col=1
            )

        st.plotly_chart(fig, use_container_width=True)

        # MACD
        st.markdown('<div class="section-title">◈ MACD</div>',
                    unsafe_allow_html=True)
        fig_macd = go.Figure()
        fig_macd.add_trace(go.Scatter(
            x=df["Date"], y=df["MACD"],
            line=dict(color="#00ff88", width=2),
            name="MACD"
        ))
        fig_macd.add_trace(go.Scatter(
            x=df["Date"], y=df["MACD_Signal"],
            line=dict(color="#ff2d78", width=1.5),
            name="Signal"
        ))
        colors_macd = [
            "#00ff88" if v >= 0 else "#ff2d78"
            for v in df["MACD_Histogram"]
        ]
        fig_macd.add_trace(go.Bar(
            x=df["Date"], y=df["MACD_Histogram"],
            marker_color=colors_macd,
            name="Histogram", opacity=0.7
        ))
        fig_macd.update_layout(
            **plot_layout("MACD INDICATOR"),
            height=300
        )
        st.plotly_chart(fig_macd, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 3 — PORTFOLIO
# ══════════════════════════════════════════════════════════════════════════════
elif "PORTFOLIO" in page:
    st.markdown('<div class="section-title">◈ PORTFOLIO ANALYSIS</div>',
                unsafe_allow_html=True)

    port_data = get_portfolio_data(
        DEFAULT_STOCKS, start_date, end_date
    )

    rows = []
    for ticker, df in port_data.items():
        s    = get_summary(df, ticker)
        risk = compute_risk_metrics(df)
        rows.append({
            "Ticker":      ticker,
            "Price":       f"${s['latest_close']}",
            "Change %":    s["change_pct"],
            "Signal":      s["signal"],
            "RSI":         s["rsi"],
            "Return %":    s["total_return"],
            "Sharpe":      risk["sharpe_ratio"],
            "Max DD %":    risk["max_drawdown"],
            "Win Rate %":  risk["win_rate"],
            "Volatility %":risk["annual_vol"],
        })

    port_df = pd.DataFrame(rows)

    # Summary cards
    c1,c2,c3,c4 = st.columns(4)
    buys  = len(port_df[port_df["Signal"]=="BUY"])
    sells = len(port_df[port_df["Signal"]=="SELL"])
    holds = len(port_df[port_df["Signal"]=="HOLD"])
    avg_ret = round(port_df["Return %"].mean(), 2)

    for col, val, lbl, color in zip(
        [c1,c2,c3,c4],
        [buys, sells, holds, f"{avg_ret}%"],
        ["BUY SIGNALS","SELL SIGNALS","HOLD SIGNALS","AVG RETURN"],
        ["#00ff88","#ff2d78","#ffd700","#00fff0"]
    ):
        with col:
            st.markdown(f"""
            <div class="glass-card">
                <div class="card-val" style='color:{color}'>{val}</div>
                <div class="card-lbl">{lbl}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown('<div class="neon-divider"></div>', unsafe_allow_html=True)
    st.dataframe(port_df, use_container_width=True, hide_index=True)

    st.markdown('<div class="neon-divider"></div>', unsafe_allow_html=True)
    col1, col2 = st.columns(2)

    with col1:
        fig = px.bar(
            port_df, x="Ticker", y="Return %",
            color="Return %",
            color_continuous_scale=[
                [0,"#ff2d78"],[0.5,"#ffd700"],[1,"#00ff88"]
            ],
            title="TOTAL RETURNS BY STOCK"
        )
        fig.update_layout(
            **plot_layout("TOTAL RETURNS"),
            coloraxis_showscale=False,
            height=350
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        port_df["Sharpe_Size"] = port_df["Sharpe"].clip(lower=0.1)
        fig2 = px.scatter(
            port_df,
            x="Volatility %", y="Return %",
            size="Sharpe_Size",
            color="Sharpe",
            hover_name="Ticker",
            color_continuous_scale=[
                [0,"#ff2d78"],[0.5,"#ffd700"],[1,"#00ff88"]
            ],
            title="RISK vs RETURN"
        )
        fig2.update_layout(
            **plot_layout("RISK vs RETURN"),
            coloraxis_showscale=False,
            height=350
        )
        st.plotly_chart(fig2, use_container_width=True)

    csv = port_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️  DOWNLOAD PORTFOLIO CSV",
        csv, "portfolio.csv", "text/csv"
    )


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 4 — SIGNALS
# ══════════════════════════════════════════════════════════════════════════════
elif "SIGNALS" in page:
    st.markdown('<div class="section-title">◈ TRADING SIGNALS</div>',
                unsafe_allow_html=True)

    df = get_data(selected_ticker, start_date, end_date)
    if df.empty:
        st.error(f"❌ No data for {selected_ticker}")
    else:
        # Signal chart
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df["Date"], y=df["Close"],
            line=dict(color="#00fff0", width=1.5),
            name="Price"
        ))

        # BUY signals
        buy_df = df[df["Signal"] == "BUY"]
        fig.add_trace(go.Scatter(
            x=buy_df["Date"], y=buy_df["Close"],
            mode="markers",
            marker=dict(
                symbol="triangle-up",
                size=12,
                color="#00ff88",
                line=dict(color="#00ff88", width=2)
            ),
            name="BUY"
        ))

        # SELL signals
        sell_df = df[df["Signal"] == "SELL"]
        fig.add_trace(go.Scatter(
            x=sell_df["Date"], y=sell_df["Close"],
            mode="markers",
            marker=dict(
                symbol="triangle-down",
                size=12,
                color="#ff2d78",
                line=dict(color="#ff2d78", width=2)
            ),
            name="SELL"
        ))

        fig.update_layout(
            **plot_layout(f"{selected_ticker} — BUY/SELL SIGNALS"),
            height=500
        )
        st.plotly_chart(fig, use_container_width=True)

        # Signal table
        st.markdown('<div class="section-title">◈ SIGNAL HISTORY</div>',
                    unsafe_allow_html=True)
        sig_df = df[df["Signal"] != "HOLD"][[
            "Date","Close","Signal","RSI","MACD"
        ]].tail(20)
        sig_df["Date"] = sig_df["Date"].astype(str)
        st.dataframe(
            sig_df.sort_values("Date", ascending=False),
            use_container_width=True,
            hide_index=True
        )

        # Returns distribution
        st.markdown('<div class="section-title">◈ RETURNS DISTRIBUTION</div>',
                    unsafe_allow_html=True)
        fig2 = go.Figure()
        fig2.add_trace(go.Histogram(
            x=df["Daily_Return"].dropna(),
            nbinsx=50,
            marker_color="#00ff88",
            opacity=0.75,
            name="Daily Returns"
        ))
        fig2.add_vline(
            x=0,
            line_dash="dot",
            line_color="#ff2d78",
            opacity=0.7
        )
        fig2.update_layout(
            **plot_layout("DAILY RETURNS DISTRIBUTION"),
            height=350
        )
        st.plotly_chart(fig2, use_container_width=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE 5 — RISK METRICS
# ══════════════════════════════════════════════════════════════════════════════
elif "RISK" in page:
    st.markdown('<div class="section-title">◈ RISK METRICS DASHBOARD</div>',
                unsafe_allow_html=True)

    df   = get_data(selected_ticker, start_date, end_date)
    if df.empty:
        st.error(f"❌ No data for {selected_ticker}")
    else:
        risk = compute_risk_metrics(df)
        s    = get_summary(df, selected_ticker)

        c1,c2,c3,c4 = st.columns(4)
        for col, val, lbl, color in zip(
            [c1,c2,c3,c4],
            [risk["sharpe_ratio"],
             f"{risk['max_drawdown']}%",
             f"{risk['var_95']}%",
             f"{risk['annual_vol']}%"],
            ["SHARPE RATIO","MAX DRAWDOWN","VaR (95%)","ANNUAL VOL"],
            ["#00ff88","#ff2d78","#ffd700","#00fff0"]
        ):
            with col:
                st.markdown(f"""
                <div class="glass-card">
                    <div class="card-val" style='color:{color}'>{val}</div>
                    <div class="card-lbl">{lbl}</div>
                </div>
                """, unsafe_allow_html=True)

        c5,c6,c7,c8 = st.columns(4)
        for col, val, lbl, color in zip(
            [c5,c6,c7,c8],
            [f"{risk['win_rate']}%",
             f"{risk['avg_gain']}%",
             f"{risk['avg_loss']}%",
             f"{s['total_return']}%"],
            ["WIN RATE","AVG GAIN","AVG LOSS","TOTAL RETURN"],
            ["#00ff88","#00ff88","#ff2d78",
             pct_color(s["total_return"])]
        ):
            with col:
                st.markdown(f"""
                <div class="glass-card">
                    <div class="card-val" style='color:{color}'>{val}</div>
                    <div class="card-lbl">{lbl}</div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown('<div class="neon-divider"></div>', unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            # Cumulative return chart
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=df["Date"],
                y=df["Cum_Return"] * 100,
                fill="tozeroy",
                fillcolor="rgba(0,255,136,0.08)",
                line=dict(color="#00ff88", width=2),
                name="Cumulative Return %"
            ))
            fig.update_layout(
                **plot_layout("CUMULATIVE RETURN %"),
                height=350
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            # Volatility chart
            fig2 = go.Figure()
            fig2.add_trace(go.Scatter(
                x=df["Date"],
                y=df["Volatility_20"],
                fill="tozeroy",
                fillcolor="rgba(255,45,120,0.08)",
                line=dict(color="#ff2d78", width=2),
                name="20D Volatility"
            ))
            fig2.update_layout(
                **plot_layout("ROLLING 20D VOLATILITY"),
                height=350
            )
            st.plotly_chart(fig2, use_container_width=True)

        # Drawdown chart
        st.markdown('<div class="section-title">◈ DRAWDOWN ANALYSIS</div>',
                    unsafe_allow_html=True)
        returns   = df["Daily_Return"].dropna() / 100
        cum       = (1 + returns).cumprod()
        roll_max  = cum.cummax()
        drawdown  = (cum - roll_max) / roll_max * 100

        fig3 = go.Figure()
        fig3.add_trace(go.Scatter(
            x=df["Date"].iloc[-len(drawdown):],
            y=drawdown.values,
            fill="tozeroy",
            fillcolor="rgba(255,45,120,0.1)",
            line=dict(color="#ff2d78", width=1.5),
            name="Drawdown %"
        ))
        fig3.update_layout(
            **plot_layout("PORTFOLIO DRAWDOWN %"),
            height=300
        )
        st.plotly_chart(fig3, use_container_width=True)
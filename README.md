# 📈 StockAI — Stock Market Data Analyzer

![Python](https://img.shields.io/badge/Python-3.8+-blue?style=flat-square&logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red?style=flat-square&logo=streamlit)
![YFinance](https://img.shields.io/badge/Data-Yahoo%20Finance-purple?style=flat-square)
![Status](https://img.shields.io/badge/Status-Complete-brightgreen?style=flat-square)

---

## 📌 Overview
An AI-powered stock market analyzer that fetches live data
from Yahoo Finance, computes technical indicators, generates
BUY/SELL/HOLD signals, analyzes portfolio risk, and displays
everything on a stunning Cyberpunk Trading Dashboard.

---

## 📸 Dashboard Preview

### 🏠 Market Overview
![Overview](images/overview.png)

### 📈 Stock Analysis
![Analysis](images/analysis.png)

### 💼 Portfolio
![Portfolio](images/portfolio.png)

### ⚡ Signals
![Signals](images/signals.png)

### 📊 Risk Metrics
![Risk](images/risk.png)

---

## 🎯 Problem Statement
Retail investors and analysts need powerful tools to analyze
stock trends, compute risk, and generate signals — without
paying for expensive terminals like Bloomberg or Reuters.
This project builds a free, open-source alternative using
Python and public APIs.

---

## 🏢 Industry Use Cases
| Role | Use Case |
|------|----------|
| Retail Investor | Track portfolio and get signals |
| Financial Analyst | Risk metrics and trend analysis |
| Data Analyst | Stock data visualization |
| FinTech Developer | Build trading tools |
| Business Analyst | Market research and reporting |

---

## 🛠️ Tech Stack
| Tool | Purpose |
|------|---------|
| Python | Core language |
| yfinance | Live stock data from Yahoo Finance |
| Pandas / NumPy | Data processing |
| Streamlit | Cyberpunk dashboard |
| Plotly | Interactive candlestick charts |
| TA Library | Technical indicators |

---

## 📁 Folder Structure

```
Stock-Market-Analyzer/
│
├── data/                  # Stock CSV files
├── src/
│   ├── fetch_data.py      # Yahoo Finance fetcher
│   ├── indicators.py      # Technical indicators
│   └── analysis.py        # Risk + portfolio analysis
├── app/
│   └── dashboard.py       # Cyberpunk dashboard
├── outputs/               # Portfolio CSV
├── reports/               # Analysis TXT reports
├── images/                # Screenshots
├── requirements.txt
├── main.py
└── README.md
```
---

## ⚙️ Installation
```bash
# 1. Clone the repo
git clone https://github.com/Neha-Joshi05/Stock-Market-Analyzer.git
cd Stock-Market-Analyzer

# 2. Install libraries
pip install -r requirements.txt

# 3. Run the project
python main.py
```

---

## 🚀 How to Run
```bash
python main.py
```
Dashboard opens at → **http://localhost:8501**

---

## 📊 Dashboard Pages
| Page | Feature |
|------|---------|
| 🏠 Market Overview | Live prices + normalized comparison |
| 📈 Stock Analysis | Candlestick + MA + RSI + MACD + BB |
| 💼 Portfolio | Multi-stock comparison + risk table |
| ⚡ Signals | BUY/SELL markers + returns distribution |
| 📊 Risk Metrics | Sharpe + VaR + Drawdown + Volatility |

---

## 🧠 Technical Indicators
| Indicator | Description |
|-----------|-------------|
| MA 20/50/200 | Simple Moving Averages |
| EMA 12/26 | Exponential Moving Averages |
| RSI | Relative Strength Index (14) |
| MACD | 12/26/9 Moving Average Convergence |
| Bollinger Bands | 20 period / 2 standard deviations |
| Support/Resistance | 20 period rolling high/low |

---

## 📉 Risk Metrics
| Metric | Description |
|--------|-------------|
| Sharpe Ratio | Risk-adjusted return |
| Max Drawdown | Largest peak to trough loss |
| VaR (95%) | Value at Risk |
| Annual Volatility | Annualized standard deviation |
| Win Rate | % of profitable days |

---

## 🎯 Signal Logic
| Signal | Condition |
|--------|-----------|
| BUY | MA20 crosses above MA50 + RSI < 70 |
| SELL | MA20 crosses below MA50 + RSI > 30 |
| HOLD | No crossover detected |

---

## 📚 Learning Outcomes
- Live API data fetching with yfinance
- Technical indicator calculation
- Financial risk metrics
- Signal generation logic
- Candlestick chart visualization
- End-to-end financial analytics project

---

## 👤 Author
**NEHA JOSHI**
- GitHub: https://github.com/Neha-Joshi05/Stock-Market-Analyzer.git
- LinkedIn: https://www.linkedin.com/in/neha-joshi-0851a2322?utm_source=share_via&utm_content=profile&utm_medium=member_android

---

## ⭐ Star this repo if you found it helpful!
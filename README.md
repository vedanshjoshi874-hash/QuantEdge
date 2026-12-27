# QuantEdge

Historical, long-only Indian equity research with five explainable factors. The selected strategy uses trend (10%), momentum (20%), volume confirmation (20%), volatility (20%) and Relative Market Resilience (30%). Closing scores of at least 25 queue buys. Scores of zero or below queue exits. Orders execute at the next open subject to risk rules.

[Strategy review](STRATEGY_REVIEW.md) · [Methodology](RESEARCH.md) · [Progress](PROGRESS.md)

## Run locally

Use Python 3.12 and the existing virtual environment. For a fresh checkout create it with `python3 -m venv .venv` first.

```bash
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python download_data.py
.venv/bin/python run_backtest.py --period development --ablation
.venv/bin/python run_backtest.py --period validation --ablation
.venv/bin/python -m pytest -q
.venv/bin/python -m streamlit run dashboard.py
```

Use the downloader only where your data access permits it. [Yahoo Finance prohibits redistribution](https://help.yahoo.com/kb/SLN2310.html). This checkpoint excludes raw data, backups, daily curves, signals and trade ledgers. The downloader uses yfinance daily history with corporate actions and auto-adjustment disabled from 1 January 2021 through 31 December 2025. It skips existing files. The two backtests generate the local files needed for replay tests and the dashboard, and refresh the working copies of the summaries. Compare these with the tagged summaries if the vendor revises history.

The dashboard reads results/research/volume for 2022–24 development and 2025 validation. It uses the local daily prices for historical candles. Full replay requires the original sorted CSV snapshot in data/raw for TCS.NS, RELIANCE.NS, LT.NS, TITAN.NS, SUNPHARMA.NS and NSEI, including 2021 warm-up. Raw files are excluded from Git. Preserve the local snapshot and backups. A fresh vendor download may change historical adjustments. Check redistribution rights before publication.

## Architecture

download_data.py validates OHLCV. engine.py constructs signals and simulates positions, stops, dividends and fees. optimize.py produced the development grid. run_backtest.py verifies the selected configuration against results/research/candidate.json and writes equity, trades, signals and diagnostics. dashboard.py displays historical decisions and portfolio results. No broker connection or live advice.

The final holdout remains sealed pending explicit approval. No deployment or push is authorized.

## Backtesting methodology

The 2021 warm-up feeds a 2022–24 development grid of 112 configurations. Selection combines the candidate Sharpe with the median and weakest nearby Sharpes. Validation uses 2025 with unchanged parameters. Each window starts flat with ₹100,000, trades whole shares at the next open, and liquidates at the last close. Costs are 0.20% per side. A two-ATR trailing stop, 1% planned risk per trade, 20% position cap, 5% monthly loss trigger and 10% portfolio drawdown trigger constrain exposure.

## Historical results

| Window | Net return | Nifty 50 price return | Max drawdown | Annualized Sharpe | Trades |
|---|---:|---:|---:|---:|---:|
| Development 2022–24 | 18.80% | 34.15% | −6.07% | 1.112 | 75 |
| Validation 2025 | 1.34% | 10.05% | −3.06% | 0.340 | 24 |

## Limitations

The strategy lagged Nifty in both periods. The price index excludes dividends while the strategy credits them on ex-date. The fixed universe can introduce survivorship bias. Parameter search increases overfitting risk. Only 24 validation trades closed, and raising costs to 0.40% per side turned validation negative. Daily bars cannot guarantee fills or prevent gap losses. These historical simulations do not predict future returns.

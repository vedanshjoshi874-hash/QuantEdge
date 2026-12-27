# QuantEdge: Phase 1

Historical data pipeline for the Dumroo 5-Factor Trading Decision System hackathon. No real-money trading. This is a starter, not the final engine.

## Setup (Ubuntu)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python download_data.py
python -m pytest -q
```

The download needs internet access. The script saves Yahoo Finance daily OHLCV and corporate action fields as CSV and reports coverage, not returns. Yahoo Close is generally split-adjusted, not dividend-adjusted; verify corporate actions and align EPS share basis before backtesting. Do not mix adjusted close with unadjusted OHLC. The data are for personal research; check redistribution terms before publishing raw files. Verify missing trading sessions against the benchmark and exchange calendars in the next phase.

## PEG data

`data/fundamentals/eps.csv` is a header-only template, not fake data. Collect consolidated quarterly diluted EPS, quarter-end date, original filing publication date, reporting scope, and source URL from official NSE filings. Preserve revisions separately; only use information available before the decision time. As a conservative rule use filings starting on the next trading session after publication. Eight consecutive quarterly EPS observations are required for trailing PEG. For the 2022 start, collect EPS from 2020 onward (and earlier if needed). Align split/bonus share basis as of the signal date. Non-positive trailing EPS or growth makes PEG unavailable; don't substitute today's PEG. If reliable EPS coverage cannot be obtained, switch to volume confirmation before inspecting holdout results.

## Split

2021 warm-up; 2022–2024 development; 2025 validation; 2026 final holdout. Do not evaluate the holdout until the strategy and costs are frozen. `config.json` contains initial hypotheses.

## Next phase

Implement five bounded factor scores, then a portfolio simulator with next-session execution, cost model, risk controls, ablation and benchmark. Keep a fixed universe and document selection/survivorship bias, missing data and corporate action treatment. No backtest results have been produced yet.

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

The final holdout remains sealed pending explicit approval. Publication of the strategy freeze does not authorize evaluation.

## Backtesting methodology

The 2021 warm-up feeds a 2022–24 development grid of 112 configurations. Selection combines the candidate Sharpe with the median and weakest nearby Sharpes. Validation uses 2025 with unchanged parameters. Each window starts flat with ₹100,000, trades whole shares at the next open, and liquidates at the last close. Costs are 0.20% per side. A two-ATR trailing stop, 1% planned risk per trade, 20% position cap, 5% monthly loss trigger and 10% portfolio drawdown trigger constrain exposure.

## Historical results

| Window | Net return | Nifty 50 price return | Max drawdown | Annualized Sharpe | Trades |
|---|---:|---:|---:|---:|---:|
| Development 2022–24 | 18.80% | 34.15% | −6.07% | 1.112 | 75 |
| Validation 2025 | 1.34% | 10.05% | −3.06% | 0.340 | 24 |

## Limitations

The strategy lagged Nifty in both periods. The price index excludes dividends while the strategy credits them on ex-date. The fixed universe can introduce survivorship bias. Parameter search increases overfitting risk. Only 24 validation trades closed, and raising costs to 0.40% per side turned validation negative. Daily bars cannot guarantee fills or prevent gap losses. These historical simulations do not predict future returns.

## Independent audit and pre-holdout operation

Read [the audit](INDEPENDENT_AUDIT.md) and [the pre-holdout review](PRE_HOLDOUT_REVIEW.md). The 2025 window is diagnostic validation. Previous validation artifacts existed before this review. Historical 2026 files were previously downloaded for alignment checks only. They have never been used for optimization or performance evaluation.

A fresh checkout can run `.venv/bin/python -m pytest -q -rs` before downloading anything. The synthetic tests exercise isolated fake data and a throwaway Git repository. The two historical tests in tests/test_replay.py require the local snapshot, and ledger parity requires generated reports. The dashboard shows saved summaries and setup instructions when local files are absent. Use the exact pinned Python packages with Python 3.12.

## Controlled evaluation procedure

**Wait for explicit approval of the full frozen commit hash before downloading or evaluating.** The research runner accepts only development and validation. All three controlled commands verify the clean frozen commit, checksums and package versions.

The approved evaluation window runs from **2026-01-01 through 2026-12-24 inclusive**. The expected last trading session is 2026-12-24. Yahoo's exclusive end is 2026-12-25. [NSE/CMTR/71775, item 15](https://nsearchives.nseindia.com/content/circulars/CMTR71775.pdf) lists 25 December as a holiday. The previously documented 15 January holiday correction remains in effect.

**Unresolved corporate-action bias.** Both the strategy and equal-weight basket held Reliance across the July 2023 JFSL demerger. Vendor rebasing prevents reliable reconciliation of the separate entitlement. The size and direction of the residual return bias are unknown. The owner accepted this limitation for the hackathon. It must remain visible in the final research report. No speculative adjustment was applied.

Before freezing, review the candidate and risk constants. Verify the manifest with `sha256sum -c results/research/manifest.sha256`. For a reviewed code revision only, regenerate the manifest in the exact order below before committing. Do not regenerate to bypass a failed check.

```bash
sha256sum engine.py download_data.py holdout.py run_backtest.py optimize.py dashboard.py config.json requirements.txt results/research/candidate.json > results/research/manifest.sha256
```

Only after approval, set APPROVED_SHA to the approved 40-character commit hash. Run the following commands individually from the repository root. Stop on any failure. Reconciliation verifies the saved snapshot without reserving an evaluation or computing returns. Evaluation repeats those checks before the one-shot simulation.

```bash
.venv/bin/python holdout.py download --approved --frozen-commit "$APPROVED_SHA" --cutoff 2026-12-24 --last-session 2026-12-24
.venv/bin/python holdout.py reconcile --approved --frozen-commit "$APPROVED_SHA" --cutoff 2026-12-24 --last-session 2026-12-24
.venv/bin/python holdout.py evaluate --approved --frozen-commit "$APPROVED_SHA" --cutoff 2026-12-24 --last-session 2026-12-24
```

The snapshot in data/holdout includes warm-up history. The script never writes to data/raw. It removes the verified exchange holiday and requires matching dates and pre-2026 OHLCV, dividends and split histories. A vendor revision stops the run. Preserve the evidence and investigate any discrepancy before proceeding. No automated replacement or retry of reserved runs is allowed.

Only results/holdout/metrics.json and complete.json are eligible for publication after separate review. Treat a missing or inconsistent completion record as an incomplete evaluation, even if files exist. Preserve the directory for manual review. No performance should be inferred from partial output. Do not publish the vendor data, signals, ledgers or daily curves. No optimization or ablation is allowed in this workflow.

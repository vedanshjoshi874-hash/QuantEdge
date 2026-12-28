# QuantEdge

**Research-driven. Risk-aware. Explainable.**

Historical, long-only Indian equity research with five explainable factors. The selected strategy uses trend (10%), momentum (20%), volume confirmation (20%), volatility (20%) and Relative Market Resilience (30%). Closing scores of at least 25 queue buys. Scores of zero or below queue exits. Orders execute at the next open subject to risk rules.

[Strategy review](STRATEGY_REVIEW.md) · [Methodology](RESEARCH.md) · [Progress](PROGRESS.md)

## Accepted official result

**The 2026 portfolio lost ₹3,535.76 and finished at ₹96,464.24.** It trailed the Nifty 50 price index by 0.22 percentage points and the equal-weight basket by 3.36 points, using unrounded returns. The strategy lagged both benchmarks in all three windows. The observed holdout is closed. Do not rerun it or use it to select parameters.

[Final research report](FINAL_HOLDOUT_REPORT.md) · [Official metrics](results/holdout/metrics.json) · [Completion metadata](results/holdout/complete.json) · [Monthly summary](results/holdout/monthly.csv)

| Metric | Development 2022–24 | Diagnostic 2025 | Official 2026 |
| --- | --- | --- | --- |
| Net return | 18.80% | 1.34% | -3.54% |
| Final value | ₹118,803.41 | ₹101,342.53 | ₹96,464.24 |
| CAGR | 5.93% | 1.35% | -3.62% |
| Nifty 50 price index | 34.15% | 10.05% | -3.31% |
| Equal-weight basket | 51.75% | 7.74% | -0.17% |
| Maximum drawdown | -6.07% | -3.06% | -4.52% |
| Sharpe · 0% | 1.112 | 0.340 | -0.929 |
| Sharpe · assumed 6% | 0.036 | -1.039 | -2.397 |
| Win rate | 44.00% | 50.00% | 28.00% |
| Profit factor | 1.808 | 1.234 | 0.583 |
| Closed trades | 75 | 24 | 25 |
| Mean invested | 31.45% | 28.45% | 17.26% |
| Mean cash | 68.55% | 71.55% | 82.74% |
| Closes invested | 75.24% | 69.08% | 61.83% |
| Months ≥ 2% | 7 / 36 | 1 / 12 | 1 / 12 |
| Monthly halt sessions | 0 | 0 | 0 |
| Portfolio halt sessions | 0 | 0 | 0 |

Each column starts with ₹100,000. Returns cover unequal windows. The holdout spans 241 sessions from 1 January through 24 December 2026 inclusive. December is partial. The 2025 results had been seen before the freeze, so validation is diagnostic. Cash earns zero. The 6% annual hurdle is a sensitivity assumption. Mean exposure and time invested use closing positions.

### Diagnostics

The [factor ablation](results/post_holdout_diagnostics/ablation.csv) and [cost sensitivity](results/post_holdout_diagnostics/costs.csv) tables are separate, post-evaluation analyses. The all-five and 20 bps rows reuse the official baseline. Every removal variant lost money in 2026. At zero modeled costs the portfolio still lost 2.26%. No parameters were changed. The comparison is descriptive and cannot establish causal contributions.

Monthly CSV returns are decimal fractions. The equity, benchmark and equal_weight columns represent the strategy, Nifty 50 price index and equal-budget basket. Excess is the strategy return minus Nifty's return in the same month.

## Backtesting methodology

The 2021 warm-up feeds a 2022–24 development grid of 112 configurations. Selection combines the candidate Sharpe with the median and weakest nearby Sharpes. Validation uses 2025 with unchanged parameters. Each window starts flat with ₹100,000, trades whole shares at the next open, and liquidates at the last close. Costs are 0.20% per side. A two-ATR trailing stop, 1% planned risk per trade, 20% position cap, 5% monthly loss trigger and 10% portfolio drawdown trigger constrain exposure.

The equal-weight basket buys whole shares of the same five stocks at the first close, retains residual cash and dividends and sells at the final close with the same fee assumptions. The Nifty price index excludes dividends. See the [independent audit](INDEPENDENT_AUDIT.md) and [historical pre-holdout review](PRE_HOLDOUT_REVIEW.md) for the controls in place before evaluation.

## Limitations

**Unresolved corporate-action bias.** Both the strategy and equal-weight basket held Reliance across the July 2023 JFSL demerger. Vendor rebasing prevents reliable reconciliation of the separate entitlement. The size and direction of the residual return bias are unknown. The owner accepted this limitation for the hackathon. It must remain visible in the final research report. No speculative adjustment was applied.

The fixed universe can introduce survivorship bias. Correlated configurations can overstate robustness. Daily bars cannot guarantee fills or prevent gap losses. Thin trade samples and cost sensitivity limit generalization. These historical simulations do not predict future returns.

## View results locally

Use Python 3.12 and start Streamlit from the project root so it loads the dark theme. The new read-only application starts at **Overview** with the verified official holdout selected when available. Choose a research window and workspace in the sidebar. On mobile, open the sidebar with the top-left control.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
sha256sum -c results/research/manifest.sha256
.venv/bin/python -m pytest -q -rs
.venv/bin/python -m streamlit run terminal.py --server.address 127.0.0.1
```

The original dashboard.py and the frozen manifest remain intact. terminal.py handles navigation and charts, terminal_data.py reads saved files and formats derived displays, and terminal.css supplies the responsive layout. The dashboard has no trading, download-from-vendor, optimization or evaluation controls.

### Public research mode

A checkout containing only tracked files needs no vendor download. For public hosting, use **terminal.py** as the entry point, deploy only public files and set the server environment variable `QUANTEDGE_PUBLIC=1`. Preview this mode with

```bash
QUANTEDGE_PUBLIC=1 .venv/bin/python -m streamlit run terminal.py --server.address 127.0.0.1
```

This setting disables reads of daily curves, stock prices, trades and individual signals in the terminal. It is not a substitute for keeping private files off the host. Use a separate, private checkout for local records. The app defaults to available local records when the switch is unset. No sample prices or signals are substituted.

| Workspace | Available from public files | Additional private detail |
|---|---|---|
| Overview | KPIs, compounded month-end levels, month-end drawdown, heatmap, annual returns and mean allocation | Daily curves and drawdown |
| Market Scanner | Coverage notice and frozen thresholds | Five-stock scores, sortable decisions and explanations by close |
| Stock Analysis | Data availability notice | Candles, EMAs, volume, recorded fills, score history and weighted contributions |
| Risk Centre | Exposure averages, risk rules and a hypothetical sizing calculator | Daily cash usage and halt flags |
| Factor Laboratory | Resilience methodology, score dispersion and remove-one comparisons | Per-stock factor contributions |
| Backtesting Lab | All-window comparison, archived grid, costs and calendar returns | No additional files needed |
| Trade Journal | Data availability notice | Search, filters, entry and exit details and filtered CSV export |
| Research Report | Frozen configuration, checks, limitations, AI disclosure and report downloads | No additional files needed |

Public charts compound the saved monthly portfolio and benchmark returns from ₹100,000. Month-end drawdown can miss daily lows, so the maximum drawdown KPI always uses the published daily statistic. The 2026 series ends on 24 December. Signal strength is absolute score magnitude, not confidence. A closing decision is distinct from a simulated fill. After the holdout, alternative fees and four-factor tests were saved separately as diagnostics.

The tests use simulated holdout data in a disposable repository. Two historical replay tests, the private terminal interaction test and the daily curve endpoint test skip when local files are unavailable. The frozen source, strategy configuration and manifest correspond to `v0.2.1-strategy-frozen` at `776436080858833d71a7bff970df6572e711aedd`. The original evaluation metadata covers the four official outputs. The release monthly CSV was derived from the saved equity curve after evaluation.

### Streamlit Community Cloud

1. Publish the dashboard checkpoint on GitHub and confirm that the branch includes the aggregate reports, terminal.py, terminal_data.py, terminal.css, .streamlit/config.toml and requirements.txt.
2. In [Streamlit Community Cloud](https://share.streamlit.io/), choose **Create app** and deploy from GitHub. Select repository `vedanshjoshi874-hash/QuantEdge`, branch `main` and entry point `terminal.py`.
3. In **Advanced settings**, choose Python 3.12 and add this top-level TOML entry in **Secrets**.

```toml
QUANTEDGE_PUBLIC = "1"
```

4. Save and deploy. Confirm **Public research mode** in the sidebar. The official overview should show ₹96,464.24 and −3.54%. Market Scanner, Stock Analysis and Trade Journal should explain why private records are unavailable.

No vendor credentials or downloads are needed. Do not upload private files to the app. The release tests compare the last plotted value of each portfolio with its corresponding starting capital times one plus the saved return, rounded to the nearest paisa. See the [Community Cloud deployment guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy).

### Optional development and diagnostic validation replay

Only for authorized data access in a separate working copy. These commands refresh research summaries and private local artifacts through 2025. A fresh vendor download may differ from the historical snapshot.

```bash
.venv/bin/python download_data.py
.venv/bin/python run_backtest.py --period development --ablation
.venv/bin/python run_backtest.py --period validation --ablation
```

[Yahoo Finance prohibits redistribution](https://help.yahoo.com/kb/SLN2310.html). Vendor files, backups, holdout snapshots, daily curves, signals, candles and trade ledgers stay private. The dashboard uses saved summaries and shows setup guidance when local detail is unavailable. There is no live broker connection.

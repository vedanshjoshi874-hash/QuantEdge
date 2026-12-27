# QuantEdge strategy review · 27 December 2026

**Strategy approved for the hackathon.** The owner still needs to approve the frozen commit hash for holdout access. It improved both historical windows but lagged Nifty every year. Validation produced only 1.34% net, with a 3.06% drawdown. The evidence supports a more active strategy than the baseline, with limited evidence of persistent excess return. No 2026 market outcomes were used. No holdout was run.

## Trading rules and weights

The selected **low_trend** portfolio buys at a closing score ≥ +25 and exits at ≤ 0. The legacy baseline used +50 and −30 with original weights. Scores range from −100 to +100. Missing active factors prevent entries. Between thresholds existing positions can remain open subject to stops. SELL closes a long position. No shorts or leverage.

| Profile | Trend | Momentum | Volume | Volatility | Relative Market Resilience |
| --- | --- | --- | --- | --- | --- |
| original | 25% | 20% | 15% | 15% | 25% |
| equal | 20% | 20% | 20% | 20% | 20% |
| resilience_focus | 15% | 15% | 20% | 20% | 30% |
| low_trend | 10% | 20% | 20% | 20% | 30% |

Trend measures the 20/50 EMA spread. Momentum combines RSI and ten-session return. Volume measures directional confirmation against the prior 20-session median. Volatility rewards low ATR/price ranks over 126 sessions. Relative Market Resilience measures mean stock excess return on down-index days over 60 sessions, requiring at least five declines.

Signals at close queue for the next open, exits first. Buy priority follows score. Whole-share sizing respects available cash, 20% allocation including costs and 1% planned risk at a two-ATR stop including fees. Stops trail after close. Gaps execute at the open. The 5% monthly and 10% portfolio loss triggers are checked at open and close. Each window starts flat with ₹100,000 and ends with liquidation. The simulation assumes 20 basis points per side including slippage.

## Historical performance

Before uses archived results/volume. After uses results/research/volume. The old results/selected_strategy.json lists equal weights at 30/0, but the archived performance reports used original weights. The corrected grid reproduces the archived development baseline. Before/after comparisons include the engine corrections as well as parameter changes.

| Window | Run | Net | CAGR | Nifty | Gap (pp) | Max DD | Sharpe | Win | PF | Trades | ≥2% months |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| development | Before | 0.70% | 0.23% | 34.15% | -33.45 | -3.39% | 0.115 | 45.00% | 1.117 | 20 | 1/36 |
| development | After | 18.80% | 5.93% | 34.15% | -15.35 | -6.07% | 1.112 | 44.00% | 1.808 | 75 | 7/36 |
| validation | Before | -1.61% | -1.62% | 10.05% | -11.66 | -1.61% | -1.674 | 0.00% | 0.000 | 3 | 0/12 |
| validation | After | 1.34% | 1.35% | 10.05% | -8.71 | -3.06% | 0.340 | 50.00% | 1.234 | 24 | 1/12 |

### Calendar years

| Year | Run | Net | Nifty | Max DD | Sharpe | Win | PF | Trades |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2022 | Before | -3.21% | 2.72% | -3.39% | -1.364 | 22.22% | 0.247 | 9 |
| 2022 | After | -0.81% | 2.72% | -6.07% | -0.097 | 36.67% | 0.903 | 30 |
| 2023 | Before | 1.49% | 20.03% | -1.46% | 0.719 | 71.43% | 2.910 | 7 |
| 2023 | After | 10.69% | 20.03% | -2.74% | 1.956 | 51.61% | 2.286 | 31 |
| 2024 | Before | 2.51% | 8.80% | -1.81% | 1.123 | 50.00% | 3.530 | 4 |
| 2024 | After | 8.20% | 8.80% | -2.95% | 1.942 | 42.86% | 3.780 | 14 |
| 2025 | Before | -1.61% | 10.05% | -1.61% | -1.674 | 0.00% | 0.000 | 3 |
| 2025 | After | 1.34% | 10.05% | -3.06% | 0.340 | 50.00% | 1.234 | 24 |

Returns include open-position marks. Annual drawdown restarts from prior December equity, or initial capital at a window boundary. Daily Sharpe uses sample standard deviation, zero risk-free rate and √252. Win rate and profit factor (gross gains divided by absolute losses after costs) assign whole trades to exit year. A dash means undefined. The 2025 run starts fresh. Nifty 50 is normalized to each window’s first close. It excludes dividends while the strategy credits them. The gap in percentage points therefore favors the strategy relative to a total-return comparison.

## Development search and top ten

The grid combines BUY 15, 20, 25, 30, 35, 40, 50 with SELL −30, −15, 0, 10 and four profiles. Of 112 runs, 95 had at least 30 trades, defined Sharpe and drawdown no worse than −10%. Requiring at least three neighbors, all eligible, left 78. The ranking score is 40% own Sharpe + 40% neighbor median Sharpe + 20% neighbor minimum Sharpe. Higher worst-year return then shallower drawdown break ties. Only 2022–24 performance determines rank, after 2021 indicator warm-up.

| # | Profile | Buy | Sell | Net | Worst year | Max DD | Trades | Sharpe | Nearby median | Nearby min | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | low_trend | 25 | 0 | 18.80% | -0.81% | -6.07% | 75 | 1.112 | 1.042 | 1.016 | 1.065 |
| 2 | low_trend | 25 | 10 | 16.78% | -1.38% | -5.85% | 83 | 1.016 | 1.112 | 1.029 | 1.057 |
| 3 | low_trend | 30 | 0 | 17.59% | 1.21% | -6.43% | 58 | 1.172 | 1.065 | 0.788 | 1.052 |
| 4 | equal | 30 | 0 | 17.90% | -0.23% | -5.94% | 64 | 1.133 | 1.012 | 0.844 | 1.027 |
| 5 | resilience_focus | 25 | 0 | 18.61% | -1.25% | -5.76% | 74 | 1.106 | 0.993 | 0.935 | 1.027 |
| 6 | resilience_focus | 25 | 10 | 16.20% | -1.77% | -5.32% | 80 | 0.993 | 1.064 | 0.982 | 1.019 |
| 7 | low_trend | 25 | -15 | 17.27% | -1.28% | -6.53% | 74 | 1.022 | 1.020 | 0.985 | 1.014 |
| 8 | low_trend | 30 | 10 | 16.42% | 0.07% | -6.45% | 62 | 1.121 | 1.016 | 0.785 | 1.012 |
| 9 | low_trend | 25 | -30 | 17.27% | -1.28% | -6.53% | 74 | 1.022 | 1.017 | 0.950 | 1.006 |
| 10 | low_trend | 20 | 0 | 19.68% | -0.75% | -6.80% | 96 | 1.061 | 1.007 | 0.875 | 1.002 |

### Four immediate neighbors

Keep weights fixed and change one threshold by up to five BUY points or fifteen SELL points. Nearby columns describe each row’s own neighborhood.

| # | Profile | Buy | Sell | Net | Worst year | Max DD | Trades | Sharpe | Nearby median | Nearby min | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | low_trend | 20 | 0 | 19.68% | -0.75% | -6.80% | 96 | 1.061 | 1.007 | 0.875 | 1.002 |
| 2 | low_trend | 25 | -15 | 17.27% | -1.28% | -6.53% | 74 | 1.022 | 1.020 | 0.985 | 1.014 |
| 3 | low_trend | 25 | 10 | 16.78% | -1.38% | -5.85% | 83 | 1.016 | 1.112 | 1.029 | 1.057 |
| 4 | low_trend | 30 | 0 | 17.59% | 1.21% | -6.43% | 58 | 1.172 | 1.065 | 0.788 | 1.052 |

**Why 25/0?** Its four neighbors returned 16.78% to 19.68%, with Sharpe 1.016–1.172 and drawdown magnitude below 6.8%. At 30/0 the same weights achieved better Sharpe and a positive worst year, but the weakest nearby Sharpe fell to 0.788. Equal weights at 30/0 had a slightly shallower drawdown but a 0.844 neighborhood floor. At 20/0 the extra 0.87 percentage points required 21 more trades and deeper drawdown. Runner-up 25/10 had slightly lower drawdown but eight extra trades and lower net return. The small ranking margin supports a preference under this rule, with no statistical claim of superiority.

## Diagnostics

Each ablation removes one factor and proportionally rescales the others. These four-factor experiments do not change the selected five. Costs are charged on both entry and exit. Each stress case reruns sizing and execution.

| Removed factor / full model | Dev net | Dev DD | Dev Sharpe | Dev trades | 2025 net | 2025 DD | 2025 Sharpe | 2025 trades |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| all five | 18.80% | -6.07% | 1.112 | 75 | 1.34% | -3.06% | 0.340 | 24 |
| without trend | 16.58% | -6.26% | 0.975 | 82 | 0.07% | -4.31% | 0.037 | 25 |
| without momentum | 21.91% | -4.41% | 1.200 | 84 | -0.80% | -5.37% | -0.170 | 30 |
| without volume | 21.15% | -7.07% | 1.136 | 81 | 0.57% | -4.79% | 0.152 | 27 |
| without volatility | 3.64% | -9.02% | 0.246 | 86 | -0.51% | -2.69% | -0.114 | 19 |
| without resilience | 12.71% | -8.36% | 0.722 | 102 | -1.68% | -8.37% | -0.298 | 37 |

| bps per side | Dev net | Dev DD | Dev Sharpe | Dev trades | 2025 net | 2025 DD | 2025 Sharpe | 2025 trades |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 25.75% | -5.56% | 1.480 | 75 | 3.07% | -2.49% | 0.753 | 24 |
| 10 | 22.64% | -5.92% | 1.305 | 75 | 2.23% | -2.72% | 0.554 | 24 |
| 20 | 18.80% | -6.07% | 1.112 | 75 | 1.34% | -3.06% | 0.340 | 24 |
| 30 | 15.30% | -6.37% | 0.923 | 75 | 0.55% | -3.53% | 0.152 | 24 |
| 40 | 12.08% | -7.18% | 0.746 | 75 | -0.32% | -3.99% | -0.056 | 24 |

Removing resilience reduced development return by 6.09 percentage points and turned validation negative. Removing volatility hurt development most. Removing momentum or volume improved development but weakened validation. Rescaling changes all remaining exposures, so the diagnostics cannot isolate causal contributions. At 40 bps validation lost 0.32%. Even zero modeled costs did not close the benchmark gap.

## Audit and corrections

| Finding | Change |
|---|---|
| The optimizer loaded the whole history before slicing and retained validation rows. The runner also prepared the entire file. | Read sorted daily CSVs up to each experiment boundary, stop at the first later date and check terminal coverage. Pin the optimizer to development. |
| The runner ignored the selected thresholds and weights. The optimizer temporarily mutated engine globals. | Pass thresholds explicitly and load the research candidate for replay, including diagnostic runs. |
| Rolling percentile ranks started at 1/126, making the low-volatility endpoint asymmetric. | Map ranks 1–126 to +100 through −100. |
| A zero median volume could produce infinite relative volume and saturated confirmation. | Treat the denominator as missing and suppress the incomplete entry. |
| Ranking by standalone Sharpe ignored nearby failures. | Add neighborhood eligibility and the composite ranking above. This is a research design change. |
| Alternate costs could overwrite the main output. | Separate research, legacy and custom-cost paths. |

The audit found no demonstrated future-price dependency in the factor formulas. Existing close-to-next-open execution, gap stops, prior-close dividend eligibility, fee-aware sizing and end liquidation were retained. Search runs skip signal logging. A regression test compares equity with and without that logging.

## Verification and open issues

**13 tests passed in 10.22 seconds** using `.venv/bin/python -m pytest -q`. Tests cover data bounds and duplicates, causal indicator prefixes, reviewed defaults, exact threshold boundaries, saved development and validation replays, missing scores, volume and score bounds, fees, sizing, dividend dates, gap stops, final liquidation, cutoff, cash, benchmark and logging parity. The original five manifest checks passed before the volume-only cleanup. A refreshed manifest covers the current implementation. The four archived and selected ledgers reconcile to terminal equity and benchmark returns agree with saved curves.

- PEG is excluded for this hackathon. Reliable point-in-time earnings vintages and consistent share adjustments could not be established within the deadline. Volume confirmation is the permanent fifth input alongside trend, momentum, volatility and Relative Market Resilience. No fundamental data collection is planned.
- The universe of TCS, Reliance, L&T, Titan and Sun Pharma is fixed and subject to selection and survivorship bias. No independent exchange calendar, dividend or split reconciliation was completed. Adjusted share units and immediate dividend availability on ex-date are assumptions.
- Daily bars cannot establish actual intraday fills. Opening-price sizing assumes execution at that same open. Gaps and delayed liquidation can exceed loss limits. Liquidity, detailed taxes and variable spreads are unmodeled. Cash earns zero.
- Only 24 validation trades and one validation month above the target provide limited support. Prior validation artifacts existed. Multiple comparisons, correlated neighbors, subjective cutoffs and no walk-forward replication limit confidence. No validation-based reranking was performed.
- The cutoff assumes sorted ISO dates. The manifest covers code, configuration and candidate, including the pinned requirements file and excluding vendor data. The dashboard reads the reviewed development and validation results.
- Explicit approval is required before any final holdout evaluation. No deployment or GitHub push.

## Evidence

See [methodology](RESEARCH.md), [candidate](results/research/candidate.json), [full grid](results/research/grid.csv), [development](results/research/volume/development/), [validation](results/research/volume/validation/), legacy comparisons above (original files kept locally) and [checksums](results/research/manifest.sha256).

## Independent review addendum

The [pre-holdout review](PRE_HOLDOUT_REVIEW.md) supersedes the earlier test count and adds benchmark comparisons without changing the selection. Historical 2026 data was previously downloaded and checked for date alignment only. No optimization or performance evaluation used it. The 2025 period is diagnostic validation. Correlated neighboring configurations may overstate robustness. Remove-one ablation cannot establish causal contributions.

| Development score | Raw SD | Weighted SD |
|---|---:|---:|
| Trend | 43.31 | 4.33 |
| Momentum | 31.98 | 6.40 |
| Volume confirmation | 26.05 | 5.21 |
| Volatility | 64.54 | 12.91 |
| Relative Market Resilience | 29.44 | 8.83 |

Weight alone does not measure statistical influence. Dispersion, covariance, score crossings and exposure all matter. Resilience can favor low-beta stocks. Equal-weight buy-and-hold returned 51.75% and 7.74%, beating the strategy in both windows. Both series share a [demerger limitation](RESEARCH.md#reliance-and-jio-financial-services). Daily-bar fills, stock selection bias and high sensitivity to costs remain relevant.

## Strategy freeze

The approved evaluation window runs from **2026-01-01 through 2026-12-24 inclusive**. The expected last trading session is 2026-12-24. Yahoo's exclusive end is 2026-12-25. [NSE/CMTR/71775, item 15](https://nsearchives.nseindia.com/content/circulars/CMTR71775.pdf) lists 25 December as a holiday. The previously documented 15 January holiday correction remains in effect.

**Unresolved corporate-action bias.** Both the strategy and equal-weight basket held Reliance across the July 2023 JFSL demerger. Vendor rebasing prevents reliable reconciliation of the separate entitlement. The size and direction of the residual return bias are unknown. The owner accepted this limitation for the hackathon. It must remain visible in the final research report. No speculative adjustment was applied.

# QuantEdge | Final holdout report

**The frozen strategy lost ₹3,535.76 (3.54%) in the official 2026 holdout.** Starting with ₹100,000 on 1 January, it finished 24 December at ₹96,464.24. It trailed the Nifty 50 price index by 0.22 percentage points and the equal-weight basket by 3.36 points. The result offers no evidence of a repeatable return advantage in this window.

**Reliance corporate-action bias remains unresolved.** Both development portfolios held Reliance across its July 2023 JFSL demerger. Historical prices appear rebased, but the separate entitlement and delayed tradability cannot be reconciled reliably. The residual bias could affect development returns and the selection evidence. Its size and direction are unknown. No arbitrary adjustment was applied. The later windows started fresh without a carried JFSL position. See the [event investigation and primary sources](RESEARCH.md#reliance-and-jio-financial-services).

## Official evaluation

The sole official run used the approved v0.2.1-strategy-frozen commit `776436080858833d71a7bff970df6572e711aedd`. All three windows began flat with ₹100,000. Development used 2021 history for indicator warm-up. Researchers had already seen 2025 results, so it is diagnostic validation. The 2026 period was unseen for performance evaluation and selection, although historical files had previously been checked for date alignment. This result has now been observed and cannot be reused as a fresh holdout.

The same long-only rule applied to TCS, Reliance, L&T, Titan and Sun Pharma. Trend 10%, momentum 20%, volume confirmation 20%, volatility 20% and Relative Market Resilience 30%. Scores of 25 or more queue buys. Scores of zero or lower queue exits. Next-open execution prioritizes exits. Each side costs 20 basis points. Entries use whole shares with a 20% allocation cap, 1% planned risk and two-ATR trailing stops. Final liquidation occurs at the last close.

## Performance by window

Cumulative returns cover unequal durations. CAGR annualizes elapsed calendar time, including the partial final year. Benchmark gaps use unrounded values.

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

Only seven of 25 official trades were profitable. The winners contributed ₹4,945.33 and the losses totaled ₹8,481.09 after fees and dividends. Profit factor was 0.583, or about ₹0.58 gained for every rupee lost. TCS accounted for the largest net loss. Titan was the only profitable stock. These are realized contributions, not reasons to change the universe.

| Stock | Closed trades | Net P&L (₹) |
| --- | --- | --- |
| LT.NS | 4 | -976.95 |
| RELIANCE.NS | 1 | -402.82 |
| SUNPHARMA.NS | 9 | -455.95 |
| TCS.NS | 6 | -2,786.26 |
| TITAN.NS | 5 | +1,086.21 |

### Risk and capital use

No recorded 5% monthly or 10% portfolio loss halt occurred in any window. The 2026 maximum close-based drawdown occurred on 17 December. There were 14 trailing stops, two initial stops, three gap stops, four score exits and two scheduled liquidations. The largest realized loss was ₹967.15. Daily observations cannot exclude temporary intraday breaches. The triggers do not guarantee loss ceilings.

Average invested capital was 17.26% despite holding a position at 61.83% of session closes. Exposure was measured after each close and excludes intraday-only positions. Idle cash earned zero. Sharpe uses sample daily volatility and √252 annualization. The 6% annual sensitivity subtracts (1.06)^(1/252) − 1 from daily returns. It is a hypothetical hurdle, not a verified historical cash return.

## Monthly portfolio returns

Each cell is the change from the preceding month-end or the starting capital for a new window. December 2026 ends on the 24th. July was the only holdout month reaching 2%. September was the worst month.

| Month | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- |
| Jan | -1.50% | -0.72% | 2.85% | -0.52% | -1.12% |
| Feb | -0.64% | -0.03% | 2.38% | 0.00% | 0.00% |
| Mar | -0.28% | 1.04% | 0.11% | 0.31% | -0.57% |
| Apr | -0.03% | 0.39% | -0.69% | -0.30% | 0.55% |
| May | -1.33% | -1.07% | 0.00% | 0.24% | -0.65% |
| Jun | 0.00% | 2.98% | 0.46% | 0.03% | -0.73% |
| Jul | 3.63% | 3.62% | 4.38% | -1.65% | 2.17% |
| Aug | 0.94% | -0.44% | -0.08% | 0.80% | 0.64% |
| Sep | -1.24% | 3.22% | 0.80% | -1.80% | -3.23% |
| Oct | 1.79% | -1.55% | -2.07% | 3.42% | 0.88% |
| Nov | 0.35% | 0.95% | 0.00% | 1.94% | -0.22% |
| Dec | -2.35% | 1.97% | -0.07% | -1.04% | -1.22% |

## Separate diagnostic experiments

The following tables report cumulative net returns. The remove-one method and fee levels were already defined in the research runner. Their 2026 variants were calculated separately **after** the single official evaluation at the owner's request. They are exploratory and do not count as independent holdout tests. The all-five and 20 bps cells reuse the saved official result. No baseline was rerun, no parameter ranking was performed and no strategy change followed.

### Factor ablation

Each variant removes one factor and proportionally rescales the other four. Thresholds, risk rules and cost assumptions stay fixed. Differences can reflect signal correlations, costs, timing and changed trade counts. They do not establish a causal effect.

| Model | Development 2022–24 | Diagnostic 2025 | 2026 diagnostic comparison | 2026 trades |
| --- | --- | --- | --- | --- |
| all five | 18.80% | 1.34% | -3.54% | 25 |
| without trend | 16.58% | 0.07% | -3.85% | 29 |
| without momentum | 21.91% | -0.80% | -1.58% | 21 |
| without volume | 21.15% | 0.57% | -5.81% | 22 |
| without volatility | 3.64% | -0.51% | -0.98% | 34 |
| without resilience | 12.71% | -1.68% | -6.92% | 29 |

All five removal variants lost money in 2026. Omitting volatility reduced the loss but deepened maximum drawdown to 6.89% and raised turnover to 34 trades. Omitting resilience resulted in a 6.92% loss. These differences do not justify retrospective changes.

### Costs

Each scenario uses the indicated one-way fee for entries and exits, including its effect on position sizing. The official assumption is 20 bps per side.

| Basis points per side | Development 2022–24 | Diagnostic 2025 | 2026 diagnostic comparison | 2026 trades |
| --- | --- | --- | --- | --- |
| 0 | 25.75% | 3.07% | -2.26% | 25 |
| 10 | 22.64% | 2.23% | -2.91% | 25 |
| 20 | 18.80% | 1.34% | -3.54% | 25 |
| 30 | 15.30% | 0.55% | -4.33% | 25 |
| 40 | 12.08% | -0.32% | -5.18% | 25 |

The zero-cost holdout still lost 2.26%. Removing modeled costs improved the outcome by 1.28 percentage points but did not eliminate the loss. At 40 bps the loss widened to 5.18%. Diagnostic validation was already negative at that cost.

## Limits on interpretation

- The equal-weight basket uses the same stocks, initial whole-share budgets, fees and dividend credits. It buys at first close, holds without rebalancing and exits at last close. Nifty is a price-only, cost-free index. The strategy credits ex-date dividends immediately, which favors it relative to a dividend-excluding index. Neither comparison matches the strategy's changing exposure.
- The five-stock universe is fixed and subject to selection and survivorship bias. Corporate actions rely on vendor share adjustments. The unresolved Reliance issue is material to how the development evidence is interpreted.
- The original 112 configurations are correlated. Reusing many of the same trades can exaggerate neighborhood robustness. No walk-forward replication or statistical significance is claimed. Factor weights are not statistical influence. Resilience can favor low-beta stocks and overlap with volatility. PEG was excluded for lack of reliable point-in-time earnings.
- Daily OHLC cannot establish exact fills, opening-price sizing feasibility, liquidity or stop sequencing within a bar. Gaps may exceed planned risk. Fees and slippage are simplified, with no separate tax or payment-date model. The 2% target is a measurement, not a guaranteed return.
- Date alignment and the known exchange holiday were checked. Common vendor omissions across every instrument are not ruled out. One 241-session holdout and 25 trades cannot establish long-run performance. These are historical simulations only.

## Integrity and artifacts

The approved Git HEAD was clean before execution. All nine manifest entries and 49 package pins matched. No previous official output or snapshot existed. The download used an exclusive end of 25 December 2026. The scripted 15 January holiday correction removed that date from the five equity series. Prior history matched without relaxing tolerances. A yfinance deprecation warning about raise_errors did not prevent download. Reconciliation succeeded before evaluation.

The 241-session run completed at 2026-12-27T16:29:26.558971+00:00 on Python 3.12.3. All six snapshot hashes and four output hashes were verified after execution. The original tagged configuration has SHA-256 `c8bd0c31dea39ab9423fb214768f01bf6fd723a3dab88d989740bc08ae7b39cd`. The manifest hash is `6faa44193ec56f9992c2a32f8b9a2de903513520d870bf1a2e80e7b22ed52158`.

[Completion metadata](results/holdout/complete.json) records the full hashes, dependency versions and dates. [Official metrics](results/holdout/metrics.json) are the sole baseline. The normalized snapshot in data/holdout and private daily curves, signals and trade ledger in results/holdout remain local. Separate aggregate diagnostics are in results/post_holdout_diagnostics. The frozen source, configuration and manifest remain unchanged.

All 27 tests passed, including synthetic CLI and historical replay checks. Streamlit AppTest verified the main Final holdout window and the Official holdout comparison page. No test repeated the official evaluation.

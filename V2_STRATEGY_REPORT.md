# QuantEdge V2 experimental results

**Keep V1 intact.** None of 30 rules passed the predeclared substantial improvement test. Even the highest development return, A04 at 22.26%, fell short of the required 23.80% and trailed both benchmarks. All V2 candidates lost money in 2026. These results support further investigation only.

## What the selection picked

The [protocol](V2_RESEARCH_PLAN.md) defined a consistency and risk score before experiments. It rewards annual benchmark-relative performance and Sharpe and penalizes drawdown and trading frequency. The code interprets eight trades per training year as a minimum annualized count across the training span. Twenty-eight rules qualified. The [development ranking inputs](v2/results/selection.csv) yielded A05, B07, C08 and D06 within families. The [lock](v2/results/lock.json) records the overall B07 selection and source checksums before the later-period V2 comparisons. Prior V1 outcomes were already known when designing this study.

B07 uses 10/20/20/20/30 percent trend, momentum, volume, volatility and resilience. Every tenth session starting at the first close, it ranks new candidates scoring at least 15 and positive-scoring incumbents. Within five-point score bands, trailing 20-session stock return minus Nifty return determines priority, followed by exact score and symbol. This changes execution priority without a sixth weighted factor. Four slots, no minimum rotation age, daily score exit at zero or lower, two-ATR protection. A and D change weights with the Nifty regime. C changes exits. D06 has as many slots as stocks, so priority primarily matters under cash constraints.

Compared with V1, B07 gained 2.10 percentage points in development, improved zero-rate Sharpe from 1.11 to 1.31 and profit factor from 1.81 to 1.94. Win rate fell from 44.00% to 41.67%, completed trades from 75 to 72 and average investment from 31.45% to 28.19%. It beat V1 in 2022 and 2024 but lagged Nifty by 13.25 points over development. The utilization objective failed. A05 invested 40.6% but its 96 trades, lower Sharpe and deeper drawdown hurt its score.

## Annual and benchmark comparison

Returns, drawdown and average capital invested are percentages. Dev covers continuous 2022–24. Each starred year starts afresh at ₹100,000. 2025 is diagnostic and 2026 ends December 24. Both are retrospective for V2. Only V1 has an official 2026 holdout, read from its existing artifacts. Nifty is a price index. Basket is a same-stock equal-budget buy and hold with costs and dividends. A dash means a strategy statistic is omitted for a benchmark.

|Rule|2022|2023|2024|2025*|2026*|Dev total|Dev DD|Sharpe|Invested|Trades|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|Nifty|2.72|20.03|8.80|10.05|-3.31|34.15|—|—|—|—|
|Basket|4.58|32.37|9.62|7.74|-0.17|51.75|—|—|—|—|
|V1|-0.81|10.69|8.20|1.34|-3.54|18.80|-6.07|1.11|31.5|75|
|A01|-1.36|13.91|2.55|-0.15|-9.15|15.22|-7.06|0.71|44.9|122|
|A02|0.05|14.07|2.02|-0.94|-4.70|16.43|-5.74|0.83|38.3|96|
|A03|1.52|10.83|4.57|-2.41|-4.03|17.66|-4.48|0.95|34.3|81|
|A04|-2.56|18.14|6.20|-0.19|-6.45|22.26|-7.81|0.95|46.6|117|
|A05|0.59|13.59|6.46|-2.48|-5.38|21.64|-6.45|1.01|40.6|96|
|A06|1.01|10.10|3.37|0.26|-3.50|14.96|-5.29|0.80|35.5|87|
|B01|1.05|7.14|6.03|-2.72|-2.18|14.79|-4.46|1.05|23.7|73|
|B02|2.40|7.07|5.95|-1.29|-2.18|16.17|-4.41|1.15|23.7|66|
|B03|1.44|3.48|7.83|-1.07|-1.28|13.19|-4.21|1.07|19.6|57|
|B04|1.44|3.48|7.83|-1.07|-1.28|13.19|-4.21|1.07|19.6|57|
|B05|0.46|13.26|6.70|-1.73|-3.34|21.41|-5.17|1.20|33.3|88|
|B06|1.11|11.42|6.42|-1.73|-3.34|19.88|-4.85|1.13|33.1|87|
|B07|2.00|8.81|8.93|0.51|-2.30|20.90|-6.08|1.31|28.2|72|
|B08|2.00|8.81|8.93|0.51|-2.30|20.90|-6.08|1.31|28.2|72|
|C01|-2.60|16.62|6.77|-2.54|-3.81|21.27|-7.84|1.00|43.0|107|
|C02|-5.79|-2.39|0.00|-10.13|-8.87|-8.04|-10.21|-0.57|16.2|72|
|C03|-4.42|15.06|6.39|-1.79|-5.65|17.00|-9.39|0.87|40.3|133|
|C04|-5.83|-2.63|0.00|-3.15|-5.25|-8.31|-10.06|-0.61|16.3|55|
|C05|-1.28|10.61|7.39|1.11|-4.49|17.27|-6.53|1.02|31.8|74|
|C06|-2.27|9.28|5.79|-0.33|-5.88|12.98|-6.56|0.80|30.6|100|
|C07|-0.91|8.96|7.97|1.64|-3.77|16.58|-6.07|1.01|30.6|86|
|C08|-0.75|10.68|7.74|2.04|-2.67|18.36|-6.00|1.09|31.3|77|
|D01|1.85|7.50|2.26|-0.28|-0.51|11.96|-5.49|0.70|32.1|91|
|D02|1.40|10.31|2.30|0.93|-1.14|14.41|-5.38|0.74|37.6|98|
|D03|0.85|8.69|2.71|-0.59|-3.47|12.59|-4.67|0.85|28.1|74|
|D04|1.38|9.07|3.17|-1.18|-3.73|14.09|-5.32|0.85|31.5|76|
|D05|1.50|9.19|3.95|0.15|-1.08|15.21|-4.61|0.85|33.7|93|
|D06|0.94|10.07|5.58|2.03|-1.63|17.30|-5.01|0.86|39.0|99|
|D07|0.90|7.98|2.63|-0.80|-0.94|11.83|-4.46|0.74|29.6|80|
|D08|1.95|7.96|3.37|-0.56|-1.39|13.77|-5.11|0.78|33.1|81|

## Chronological tests

The expanding selector trained on 2022 chose B02 for 2023. It earned 9.75% against Nifty 19.42% and basket 31.70%. Training on 2022–23 chose B05 for 2024. It earned 5.74% against 8.75% and 8.36%. These two folds start in cash with prior indicator history. This resets entries, review schedules and benchmark bases, so the values differ from continuous annual returns above. Neither fold demonstrated benchmark outperformance. Two folds give limited evidence.

B07 earned 0.51% in 2025 versus V1 1.34%. In 2026 it lost 2.30%, less than V1 and Nifty but more than the basket. Average 2026 investment was just 11.99%, Sharpe −0.72 and profit factor 0.60. Low exposure can cushion losses even without effective stock selection. Later outcomes were excluded from the selection score.

## Drawdown, execution and exits

B07 drawdown troughs were −6.08% on 23 February 2023, −2.78% on 30 September 2025 and −4.24% on 3 December 2026. Development V1 recorded −6.07%. C02 and C04 crossed the 10% limit in 2023, reaching −10.21% and −10.06%. Their permanent halts explain the flat 2024 results. The halts column counts flagged sessions, not distinct events. Limits can be exceeded between observations.

At entry threshold 25 the patient score exit C05 lengthened median winning trades to 30 sessions from V1's 29 and returned 17.27%. Adaptive C08 had 25.5 sessions and returned 18.36%. C06 trend reversal and C07 time exits also trailed V1. This provides little support for the premature-exit hypothesis. Winner durations condition on realized profits and cannot establish what a different exit would have earned on identical entries.

## Sensitivity and attribution

B05 shortened review to five sessions, earning 21.41% with 88 trades and Sharpe 1.20. B03 cut slots to two, earning 13.19%. B08 matched B07 because a ten-session age floor adds no effective restriction at the next ten-session review. B03 and B04 also coincide. Duplicate and correlated trials overstate apparent robustness. The slot sensitivity is material.

|Cost per side in bps|0|10|20|30|40|
|---|---:|---:|---:|---:|---:|
|B07 development return %|27.60|23.90|20.90|16.92|13.93|

Even with zero fees B07 trailed Nifty. Costs affect sizing and portfolio paths. The following B07 development diagnostics remove one factor at a time and normalize remaining weights at 20 bps. Standard deviations pool stock-session scores. BUY averages describe signals, including orders that may not fill.

|Factor|Raw SD|Weighted SD|Mean BUY points|Return without factor|
|---|---:|---:|---:|---:|
|Trend|43.31|4.33|2.89|19.45%|
|Momentum|31.98|6.40|5.11|13.89%|
|Volume|26.05|5.21|2.31|17.74%|
|Volatility|64.54|12.91|10.76|3.81%|
|Relative Market Resilience|29.44|8.83|5.43|15.06%|

Volatility varied most after weighting even though resilience had the highest assigned weight. Resilience can favor low-beta stocks. Removing it reduced the observed development return by 5.84 points. Reweighting changes entry frequency, exits and risk paths, so this difference cannot establish causality.

## Reproduction and limitations

See [grid](v2/results/grid.csv), [full period metrics](v2/results/experiments.csv), [annual](v2/results/annual.csv), [monthly](v2/results/monthly.csv), [folds](v2/results/walk_forward.csv), [exits](v2/results/exits.csv), [neighbors](v2/results/neighbors.csv) and [diagnostics](v2/results/diagnostics.csv). Monthly files contain returns. Drawdowns use daily equity. The public chart samples compounded monthly values and can miss intramonth lows.

Using the existing Python environment on research/v2, verify with `sha256sum -c v2/protocol.sha256` and `.venv/bin/python -m pytest -q`. For independent replication use an isolated research/v2 copy with the authorized V1 data, ledger and equity files. Archive its v2/results directory separately before running `.venv/bin/python -m v2.research`. A lock prevents accidental repeats. Never invoke the V1 holdout. The retrospective snapshot is checked against V1 completion hashes. Earlier vendor revisions could still alter replication.

Execution uses closing signals, next opens, whole shares, costs on both legs, dividends to prior holders, gap stops, no leverage and period-end liquidation. Terminal plans at the close are estimates. Daily bars cannot resolve intraday sequencing, liquidity or execution slippage. Cash earns zero. Fixed stocks and correlated trials create selection bias. The unresolved July 2023 Reliance/Jio Financial Services entitlement can bias exposed portfolio and basket returns. No entitlement was invented. PEG is excluded. The study does not establish future profitability.

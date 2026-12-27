# QuantEdge research protocol

Use the existing local CSV snapshot. From the repository root run

```bash
.venv/bin/python -m pytest -q
.venv/bin/python run_backtest.py --period development --ablation
.venv/bin/python run_backtest.py --period validation --ablation
```

Use results/research/candidate.json for parameters and results/research/volume/{development,validation} for reports. Earlier results/volume and results/selected_strategy.json belong to prior runs. PEG is excluded for this hackathon. Reliable point-in-time earnings vintages and consistent share adjustments could not be established within the deadline. Volume confirmation is the permanent fifth input alongside trend, momentum, volatility and Relative Market Resilience. No fundamental data collection is planned. A custom --cost uses its own subdirectory. The ablation flag also runs cost scenarios.

## Selection

Use sorted ISO daily files through December 2024 for selection. Indicators warm up from 2021. Start each experiment flat with INR 100,000, retaining historical indicator state. No validation-based reranking. The existing grid tests seven buys, four sells and four weight sets. Require 30 completed trades, finite Sharpe and at most 10% observed drawdown. Within a weight set vary one threshold by at most five buy points or fifteen sell points. Require at least three neighbors and all eligible. Rank by 40% own Sharpe, 40% neighbor median and 20% neighbor minimum. Break ties by worst calendar return then drawdown. This heuristic favors local consistency and excludes grid edges with few neighbors. It cannot eliminate multiple-testing bias. No separate statistical significance claim.

## Signals and fills

All scores use information through the signal close and are bounded to ±100. Trend uses the 20/50 EMA ratio. Momentum combines 14-period smoothed RSI and ten-session price change. Volume scores signed excess over the preceding 20-session median. Volatility rewards lower ATR/price ranks over 126 sessions, mapping the first and last ranks to +100 and −100. Relative Market Resilience averages stock minus Nifty daily price returns on declining index days over 60 sessions, requiring five down days. A 1 percentage point advantage scores +100. Equal score bounds do not imply equal empirical dispersion.

Next open sells precede ranked buys. Integer quantity is limited by available cash, 20% allocation including fees and 1% planned risk including both fees at a two-ATR stop. Stops trail after close. Gaps fill at open and can exceed planned losses. Monthly 5% and permanent 10% loss halts are checked at open and close. Final liquidation at last close is scheduled in advance. No last-day entries. Fees and slippage combined are modeled as 20 bps each side. Stress runs change fills and quantities through costs. Remove-one experiments renormalize remaining weights only for diagnostics.

## Measurement and limitations

Sharpe uses daily portfolio returns including idle days, zero risk-free rate and sqrt(252). Calendar returns compound from the previous period end or initial capital. Nifty 50 starts at first session close and excludes dividends and costs. Strategy credits dividends to prior-close holders on ex-date, assuming immediate cash availability and consistent vendor split adjustments. This favors the strategy relative to a price-only index. No independent corporate-action reconciliation, payment-date modeling, taxes beyond assumed costs, liquidity simulation or exchange calendar audit. Fixed stocks introduce selection and survivorship risk. Daily bars cannot verify exact intraday fills. Earlier validation artifacts already exist, so 2025 is a diagnostic, not a pristine blind test.

The completed development search is archived in results/research/grid.csv. Replays use the selected candidate directly. Changing the candidate requires a new review.

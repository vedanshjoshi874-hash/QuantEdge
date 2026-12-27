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

## Audit additions

2025 is **diagnostic validation** because researchers had already seen validation results. Historical 2026 files were previously downloaded and checked for date alignment. They were never used to optimize parameters or evaluate performance. No new 2026 market data was accessed in the audit. [NSE/CMTR/72260](https://nsearchives.nseindia.com/content/circulars/CMTR72260.pdf) confirms that 15 January 2026 was a capital-market holiday. The isolated downloader drops only that specified holiday from all series before checking equality of trading dates. It records affected symbols and hashes normalized inputs. Common omissions across every series still require independent calendar checks.

We compare the strategy with Nifty 50 and an equal-budget basket of the same five stocks. At the first close each receives one fifth of initial capital, rounded down to whole shares including entry costs. Residual cash earns zero. Dividends after entry accrue in cash on ex-date, without reinvestment. Final close liquidation incurs the same per-side fee. There is no rebalancing or active timing. The basket is a fully invested alternative subject to share rounding. The strategy spends much of its time in cash. Nifty remains a price-only reference.

Mean invested capital equals the average of one minus cash divided by equity at each close. Mean cash uses the complementary fraction. Time in market counts closes with an open position. These measures omit intraday-only exposure. Sharpe uses daily portfolio returns including the initial session. The sensitivity calculation subtracts (1.06)^(1/252) − 1 per session before annualizing mean excess return over sample volatility. The 6% hurdle is an illustrative assumption, never an observed historical cash yield. No interest is credited.

### Factor diagnostics

Pooled sample standard deviations across 3,695 development stock-session observations use the bounded scores before and after multiplication by the fixed weights. See [dispersion](results/research/volume/development/dispersion.csv). Weighted dispersion is greatest for volatility (12.91) despite its 20% weight. Resilience at 30% has weighted dispersion 8.83. Neither a coefficient nor a marginal standard deviation accounts for covariance, threshold effects or portfolio constraints. A low-beta stock can outperform on declining days simply through lower market sensitivity. Resilience may reward defensive exposure and overlap with volatility. No beta adjustment was introduced.

Nearby configurations frequently trade the same assets on the same days. Their correlation can overstate apparent neighborhood robustness. Remove-one ablation changes weights, opportunities, turnover and costs. It cannot establish causal contributions. We retained the original fixed-threshold ablation. Frequency matching would require tuning entry rules or dropping trades and changing path-dependent risk decisions. We did not introduce that additional search.

### Reliance and Jio Financial Services

[Reliance's scheme disclosure](https://www.ril.com/sites/default/files/2023-08/Update%20on%20the%20Scheme%20of%20Arrangement.pdf) specifies one resulting-company share per eligible Reliance share on 20 July 2023. [The annual report](https://www.ril.com/sites/default/files/2024-08/RIL_ANNUALREPORT_2023-24.pdf#page=72) confirms allotment and trading from 21 August. [The NSE-hosted press archive](https://nsearchives.nseindia.com/web/sites/default/files/2023-08/PR_cc_17072023.pdf#page=64) reports a ₹2,580 special-session Reliance open and ₹261.85 implied JFSL value. This is a press account, not a vendor adjustment specification.

Local daily OHLC inspection covered 18–21 July. Relative to the 19 July close, the 20 July open, high, low and close were −1.64%, +0.30%, −1.64% and −0.12%. The observed opening gap is far smaller than the roughly 9.2% implied separation value. The series appears back-adjusted even though auto_adjust=False. Adj Close is unused. No dividend or split event in these rows books JFSL. The 2024 Reliance bonus also changes historical share units.

The strategy held 15 vendor-basis units from 11–21 July. The basket held 17 across the event. Both portfolios would have had an entitlement on the original share basis. Neither tracks a separate security, delayed tradability or its subsequent return. The strategy sold Reliance before JFSL began trading. The benchmark would have retained exposure under a literal buy-and-hold rule. The gross entitlement is economically material, but the residual error after vendor rebasing cannot be quantified from these inputs. Adding a cash amount or an unadjusted number of shares risks double counting. No invented credit was applied. Both returns are vendor-series simulations, with an unresolved economic total-return limitation.

## Frozen protocol

The approved evaluation window runs from **2026-01-01 through 2026-12-24 inclusive**. The expected last trading session is 2026-12-24. Yahoo's exclusive end is 2026-12-25. [NSE/CMTR/71775, item 15](https://nsearchives.nseindia.com/content/circulars/CMTR71775.pdf) lists 25 December as a holiday. The previously documented 15 January holiday correction remains in effect.

**Unresolved corporate-action bias.** Both the strategy and equal-weight basket held Reliance across the July 2023 JFSL demerger. Vendor rebasing prevents reliable reconciliation of the separate entitlement. The size and direction of the residual return bias are unknown. The owner accepted this limitation for the hackathon. It must remain visible in the final research report. No speculative adjustment was applied.

# QuantEdge pre-holdout review · 27 December 2026

**Approved strategy unchanged. Current infrastructure checkpoint is v0.2.1-strategy-frozen.** The exact frozen commit requires separate owner approval before any real download or evaluation. The holdout remains sealed.

The approved evaluation window runs from **2026-01-01 through 2026-12-24 inclusive**. The expected last trading session is 2026-12-24. Yahoo's exclusive end is 2026-12-25. [NSE/CMTR/71775, item 15](https://nsearchives.nseindia.com/content/circulars/CMTR71775.pdf) lists 25 December as a holiday. The previously documented 15 January holiday correction remains in effect.

**Unresolved corporate-action bias.** Both the strategy and equal-weight basket held Reliance across the July 2023 JFSL demerger. Vendor rebasing prevents reliable reconciliation of the separate entitlement. The size and direction of the residual return bias are unknown. The owner accepted this limitation for the hackathon. It must remain visible in the final research report. No speculative adjustment was applied.

## Locked behavior

The configuration, candidate and 112-row grid are unchanged from d1b5f88. Trend 10%, momentum 20%, volume confirmation 20%, volatility 20%, Relative Market Resilience 30%. BUY ≥ 25, SELL ≤ 0, 20 bps per side. TCS, Reliance, L&T, Titan and Sun Pharma remain the universe. ₹100,000 starting capital, 1% planned risk, 20% allocation cap, two-ATR stops, 5% monthly trigger and 10% portfolio halt remain unchanged. PEG stays excluded.

## Reconciliation

Local pre-edit equity and ledger files were copied before replay because granular files are excluded from Git. All seven original equity fields matched exactly on 739 development and 249 diagnostic sessions. Maximum absolute equity difference was ₹0.00 in each window. All 75 and 24 trades matched on symbol, dates, prices, quantities, P&L and entry explanation. All previous annual, monthly, ablation and cost fields matched exactly. No discrepancy required a trading correction.

The only historical trade classification changes split 68 development intraday exits into 10 initial and 58 trailing stops, and 16 diagnostic intraday exits into 16 trailing stops. Six development and two diagnostic score exits now include their triggering score. No historical month-end risk exit changed. The month-reset error was reproduced with synthetic scenarios. New benchmark, exposure, score dispersion and reason fields are additive.

| Measure | 2022–24 development | 2025 diagnostic validation |
|---|---:|---:|
| Net strategy | 18.80% | 1.34% |
| Nifty 50 price return | 34.15% | 10.05% |
| Equal-weight buy-and-hold | 51.75% | 7.74% |
| Strategy maximum drawdown | −6.07% | −3.06% |
| Mean invested | 31.45% | 28.45% |
| Mean cash | 68.55% | 71.55% |
| Sessions invested at close | 75.24% | 69.08% |
| Strategy Sharpe, zero hurdle | 1.112 | 0.340 |
| Strategy Sharpe, assumed 6% | 0.036 | −1.039 |
| Nifty Sharpe, zero / assumed 6% | 0.784 / 0.369 | 0.880 / 0.386 |
| Basket Sharpe, zero / assumed 6% | 1.083 / 0.668 | 0.676 / 0.201 |

The 6% annual hurdle is a sensitivity assumption. It is not a verified historical cash return. The strategy earns zero interest. It underperformed both benchmarks and the diagnostic return fell to −0.32% at 40 bps per side. The 2025 result is not an independent out-of-sample test.

## Verification record

- Local Python environment, pytest -q -rs, 27 passed in 44.00 seconds including both historical replay tests.
- Data-free copy of public files using the same environment, 25 passed and two explicitly skipped in 35.33 seconds. A clean dependency install was not tested.
- Nine manifest entries verified. Exact Python package versions pinned. The dashboard rendered nine charts per historical window in Streamlit AppTest. Missing-file guidance and synthetic final window passed.
- Synthetic download, read-only reconciliation and evaluation used an isolated Git fixture, generated weekday bars, a fake provider and the approved cutoff and terminal date. The flat series yielded zero strategy return. Tests checked cutoff, history drift, calendar filtering, clean tree, checksums, duplicate protection, incomplete output and corruption. No actual vendor connection was exercised. A synthetic trading calendar does not establish the real last session.
- No additional optimization or frequency-matched threshold search. No new market outcomes from 2026. Previously downloaded 2026 history was used for alignment checks only, never performance evaluation or selection.

## Outstanding limitations

The strategy and basket were exposed to Reliance's July 2023 demerger. Vendor OHLC appears adjusted, but the JFSL position cannot be reconstructed reliably. The resulting bias is unresolved. The approved scope is a vendor-series simulation. No speculative adjustment was made. The [methodology](RESEARCH.md) covers the event, exposure conventions, daily bars, fixed-universe bias, low-beta bias, correlation of neighbors and noncausal ablation. See [finding-by-finding audit](INDEPENDENT_AUDIT.md) and [controlled commands](README.md#controlled-evaluation-procedure).

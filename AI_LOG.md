# AI usage log

- Initial design and data pipeline scaffold drafted with ChatGPT.
- ChatGPT proposed trailing historical PEG instead of current PEG to avoid future information. Historical EPS availability and split alignment are not yet verified.
- Initial data-validation tests use synthetic rows only. Live downloads and strategy performance are not yet verified.
- Record actual errors, rejected suggestions, corrections and human verification here as work progresses.

## Historical data discrepancy

The validation engine detected an additional trading date
(2026-01-15) in all five equity datasets.

Verified against official NSE Circular NSE/CMTR/72260.
The equity market was closed on this date.

Removed the invalid rows, preserved original data backups,
and retained strict date alignment checks.

Source:
https://nsearchives.nseindia.com/content/circulars/CMTR72260.pdf

## 27 December 2026 · QuantEdge audit
Codex reviewed the existing engine and optimizer using AGENTS.md and UPDATE.md because PROJECT_CONTEXT.md was missing. The original optimizer sliced after loading all dates and ranked isolated Sharpe maxima. The runner ignored the selection. Added bounded loading, explicit thresholds, neighbor ranking and separate research outputs. Corrected ATR percentile endpoints and invalid volume denominators. Retained volume because the local EPS template contains no observations. No live feeds or new EPS collection. Added accounting, causality-related boundary and benchmark checks. Historical data and backups left intact.

Ran 112 configurations on development only and selected buy 25, sell 0 using the prespecified neighbor score. Ran unchanged on 2025. Net returns 18.80% development and 1.34% validation lagged Nifty in every calendar year. At 40 bps per side validation fell to −0.32%. Without resilience validation returned −1.68% and development 12.71%. Momentum removal improved development but hurt validation. All five retained. Generated annual/monthly reports, five ablations per window and cost sweeps. 11 tests passed. No holdout evaluation, push or deployment.

## Final factor decision · 27 December 2026

PEG is excluded for this hackathon. Reliable point-in-time earnings vintages and consistent share adjustments could not be established within the deadline. Volume confirmation is the permanent fifth input alongside trend, momentum, volatility and Relative Market Resilience. No fundamental data collection is planned. Removed the alternate calculation, CLI choice and obsolete test. Aligned defaults with the reviewed candidate. Historical replays matched both saved equity curves and trade P&L. No additional optimization or holdout execution.

## Public checkpoint preparation

Reviewed Yahoo Finance redistribution guidance. Excluded vendor data, backups and detailed daily or execution records. Documented local reproduction and restricted the downloader to pre-holdout dates without overwriting snapshots. No trading parameters changed. No holdout evaluation.

## Claude review follow-up · 27 December 2026

Codex implemented the independent review corrections, using the supplied findings. Historical 2026 data had previously been downloaded for date checks only. No 2026 market outcomes were examined for this task, optimized on or evaluated. Synthetic fixtures exercised both commands without network data. Replayed the unchanged candidate and its existing diagnostics. All 988 prior equity rows matched exactly.

Earlier AI work mislabeled month-end risk exits and assumed local artifacts existed. It overstated the independence of neighboring configurations. Corrected these issues and documented previous runner errors in INDEPENDENT_AUDIT.md. Rejected PEG, further tuning, artificial frequency matching and speculative JFSL cash adjustments. The vendor adjustment remains unreconciled. Official holdout, Git publication and freeze tag remain unperformed.


## v0.2.0-strategy-frozen checkpoint

The owner approved the unchanged strategy and accepted the unresolved Reliance entitlement bias for this hackathon. Keep that caveat in the final research report. The window is 1 January through 24 December 2026 inclusive. The expected final session is 24 December and the exclusive vendor end is 25 December. Added read-only reconciliation and checked date enforcement using synthetic data. All 22 tests passed, including both historical replay tests. Nine manifest entries and 49 dependency pins verified. No official snapshot or performance evaluation. Separate approval of the full commit hash is pending.


## v0.2.1-strategy-frozen

The original AI-generated fake provider missed the real timezone and timestamp resolution. Codex reproduced Claude's finding on the old implementation, applied the proposed index-type correction and added positive and negative regression cases. Numerical tolerances were unchanged. Only the holdout.py manifest entry changed. No optimization or real holdout access occurred.

## Approved one-time evaluation · 27 December 2026

Codex checked clean HEAD 776436080858833d71a7bff970df6572e711aedd, nine manifest files and 49 pins. The frozen download and read-only reconciliation passed without relaxed checks. The official evaluate command ran once. The yfinance raise_errors deprecation warning required no intervention. Final return −3.54%, below both benchmarks.

After the result was recorded, the owner-requested diagnostic comparison used five remove-one experiments and four alternate fee assumptions from the existing research protocol in a separate local folder. The 20 bps and all-five references were read from the official output. These diagnostics were outside the frozen evaluation and must not be represented as additional independent tests. No ranking, retuning or strategy changes. Codex generated the final report and read-only comparison page and verified historical ledger reconciliation, hashes, dashboard and tests. The Reliance corporate-action bias remains unresolved. Nothing was pushed.

## Accepted evaluation and aggregate release

Claude's independent review identified the date-boundary and reproducibility risks, ambiguous queued exits, incomplete benchmark comparisons and a provider timestamp precision mismatch. The corrections isolated the holdout, checked the frozen revision and historical data, preserved exit causes, measured exposure and added a cost-aware equal-weight basket. The provider fixture now reproduces second-resolution Asia/Kolkata timestamps. Only index type comparison was relaxed. Date and value checks retained their tolerances.

The team rejected PEG without verified earnings vintages, a speculative JFSL entitlement credit, frequency matching that would change trading decisions, and any further tuning after validation or holdout. The unresolved Reliance corporate-action bias remains disclosed. The official loss of 3.54% and underperformance against both benchmarks were accepted without strategy changes. Zero-cost diagnostics still lost 2.26%. The removal experiments do not establish causal effects.

Codex verified the signed-off figures from existing curves, ledgers, summaries and hashes, derived monthly returns from saved levels and prepared an aggregate-only release. No official simulation or alternative experiment was repeated.

## Read-only terminal implementation

Codex added a Streamlit entry point, presentation helpers, theme and tests. The interface reads saved reports and labels monthly approximations where daily records are private. The initial inline SVG was stripped in the browser, so the logo uses CSS. Browser checks also identified a touch toolbar overlap and an automated test caught a missing configuration file in its isolated fixture. Corrections stayed in the interface and tests. The frozen source and performance artifacts were preserved. No synthetic returns or fills are shown.

## Dashboard release verification

Codex added the approved wording changes and verified line endpoints against saved performance. The first test also captured similarly named bars. Filtering for the three line traces resolved that test issue without changing chart data. Both local and public suites passed with the expected private-data skips. No strategy or official evaluation files changed.

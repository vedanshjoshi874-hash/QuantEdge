# Independent review follow-up

Scope is the Claude findings relayed by the project owner. Severities are our implementation assessment. Reference checkpoint d1b5f88. The original audit preceded v0.2.0-strategy-frozen. The reconciliation patch is v0.2.1-strategy-frozen. No additional optimization or official evaluation occurred.

| Finding | Severity | Decision and implementation | Verification |
|---|---|---|---|
| Research downloader stops in 2025 while old runner offered a test option | Critical | Remove the test option from run_backtest.py. Add separate holdout.py download and evaluate commands with an explicit inclusive cutoff, expected last session and protected snapshot directory. | Both CLI commands ran against fake provider data in a disposable repository. Original fixture checksum unchanged. Late rows rejected. |
| Extra 15 January session and vendor history drift | High | Apply [NSE/CMTR/72260](https://nsearchives.nseindia.com/content/circulars/CMTR72260.pdf) before alignment. Compare each OHLCV and action field through validation with local history, ignoring unused Adj Close. | Synthetic holiday removed. Modified prior volume rejected. No actual 2026 price checks. |
| Unfrozen or repeated evaluation | Critical | Require explicit approval flag, exact Git HEAD, clean tracked and untracked state, tracked manifest, candidate equality and pinned packages. Validate input hashes. Reserve the result path exclusively before simulation. | Dirty tree, checksum mismatch and duplicate run rejected. Injected failure left an incomplete reservation. Completion metadata includes configuration, commit, dependencies, input and output hashes, dates and session count. |
| Accidental public release | High | Ignore snapshots and granular outputs. Allow only aggregate metrics and completion metadata for separate publication review. | Git ignore checks distinguished permitted summaries from private daily data. |
| Queued risk exit becomes score exit after month reset | High | Preserve queued reason. Gap stops override pending orders. Portfolio halt precedes monthly halt, then queued exits. Record triggering score only on an executed score exit. Separate initial and trailing stops from final liquidation. | Month boundary and drawdown fixtures passed. A queued score exit overridden by a gap has no exit score. Historical accounting unchanged. |
| Benchmark and idle-capital interpretation | High | Keep Nifty and add an equal-budget, whole-share basket with dividends, residual cash and two-sided costs. Add close-based exposure and Sharpe sensitivity. | Hand calculation and historical replays passed. Both benchmarks beat the strategy in both windows. |
| Reliance demerger entitlement | High, unresolved | Confirmed one-for-one entitlement, both portfolios exposed and evidence of rebased prices. No arbitrary economic correction. | [Corporate action investigation](RESEARCH.md#reliance-and-jio-financial-services) documents OHLC behavior, official sources and unknown residual impact. |
| Weight versus influence, defensive bias | Medium | Measure raw and weighted dispersion. Document covariance and low-beta bias. | 3,695 complete development scores per factor. Volatility has the largest weighted standard deviation. |
| Overlapping neighbors, noncausal ablation and reused validation | High | Keep original diagnostics and label 2025 diagnostic. Do not tune turnover or rerank on validation. | Original grid, diagnostic returns and strategy parameters preserved. Frequency matching deferred because it changes the experiment. |
| Dashboard assumes private artifacts and hardcodes thresholds | Medium | Show aggregate results plus setup guidance on fresh clones. Use saved thresholds. Add exposure and basket displays. Require verified completion metadata before offering holdout. | AppTest covered missing files, both historical windows and synthetic final selection. Tampered report rejected. |
| Historical tests fail without private inputs | Medium | Isolate two replay tests with explicit availability skips. Pin installed versions. | Local 27 passed. Data-free 25 passed, two skipped. |

## AI accountability

Earlier AI code loaded data beyond the intended research boundary, ignored selected thresholds in the runner, conflated risk and score exits, and assumed detailed dashboard files were public. The first two were corrected before the checkpoint. The latter two are corrected here. Earlier confidence in neighborhood stability exceeded the evidence from correlated runs. The old Sharpe used a zero hurdle without showing sensitivity to cash opportunity cost.

The team rejected the earlier PEG proposal, further validation-driven tuning and any unverified demerger credit. The initial synthetic trailing-stop test allowed an unintended repeat entry and the first duplicate-download assertion used the wrong directory. Both fixtures were corrected without altering trading rules. The independent review is a source of questions. The checks above describe what was actually verified.


## Critical reconciliation defect · v0.2.1-strategy-frozen

Claude identified a false historical-revision error. The earlier fixture omitted the provider's timezone and second precision. With synthetic Asia/Kolkata timestamps at second resolution and CSV timestamps at microsecond resolution, the previous code failed both the download rehearsal and the direct equal-history test. Four negative controls passed before the fix.

Only the index type check was disabled in the existing comparison. Index labels and row counts remain checked, with absolute and relative numerical tolerances unchanged at 1e-10. Both positive cases now pass. A shifted date, missing session, close changed by 0.000001 and changed dividend each still trigger rejection. The existing volume revision test also passes. Download, reconciliation and evaluation used synthetic holdout data only.

# QuantEdge progress · 27 December 2026

- Reviewed AGENTS.md, UPDATE.md, source, tests, config and baseline outputs. PROJECT_CONTEXT.md is absent.
- Corrected price cutoff, volatility endpoints, zero-volume handling and parameter propagation. Preserved baseline results and data.
- Phase 1 development grid launched. EPS template empty, retaining volume and Relative Market Resilience.
- Test run with .venv/bin/python -m pytest -q passed 11 tests.
- Pending candidate review, validation and diagnostics. Holdout requires explicit approval. Dashboard and submission follow evaluation.

## Phase 1 and 2 results

Completed 112 development simulations. Selected low_trend at +25/0, 20 bps each side. Four nearby Sharpes span 1.016–1.172. The +30/0 alternative had higher standalone Sharpe but its weakest neighbor scored 0.788. See RESEARCH.md and results/research.

| Period | Net | Nifty price | Sharpe | Max DD | Trades |
|---|---:|---:|---:|---:|---:|
| 2022–24 | 18.80% | 34.15% | 1.11 | −6.07% | 75 |
| 2025 | 1.34% | 10.05% | 0.34 | −3.06% | 24 |

Annual, monthly, ablation and cost files generated for both windows. Validation is weak and cost sensitive. No reranking. Pending explicit strategy and holdout approval, code freeze, one final evaluation, dashboard and submission materials.

## Volume-only review

Finalized trend 10%, momentum 20%, volume confirmation 20%, volatility 20% and Relative Market Resilience 30%. Active configuration matches the candidate. No further factor sourcing or tuning. STRATEGY_REVIEW.md includes the top ten, annual results, costs, ablation and audit. The expanded suite passed 13 tests including development and validation replay parity. Dashboard work now includes both reviewed windows, candles, monthly heatmap, cost curve and development sensitivity. Pending explicit holdout approval and submission preparation.
Streamlit AppTest passed for both periods with nine charts each. pip check found no dependency conflicts.

## Pre-holdout checkpoint preparation

Reviewed the public file list and documented local data preparation. All 13 tests passed before packaging. Raw data and detailed outputs stay local. Holdout, deployment and push remain pending separate approval.

## Independent review implementation

- Added isolated snapshot and gated evaluation, version pins, provenance, complete-run checks, exit explanations, equal-weight benchmark, exposure, assumed-rate sensitivity, factor dispersion and dashboard fallbacks.
- Replayed development and diagnostic validation with unchanged parameters. All 988 equity rows and 99 trades reconciled financially. Local tests passed 22/22. Data-free copy passed 20 with two explicit historical skips. Synthetic CLI rehearsal and dashboard rendering passed.
- Remaining decisions include the Reliance entitlement limitation, reviewed clean freeze commit and explicit approval. An approved download must later pass calendar, history and integrity checks. No actual holdout, optimization, tag or push. See PRE_HOLDOUT_REVIEW.md.


## v0.2.0-strategy-frozen checkpoint

The owner approved the unchanged strategy and accepted the unresolved Reliance entitlement bias for this hackathon. Keep that caveat in the final research report. The window is 1 January through 24 December 2026 inclusive. The expected final session is 24 December and the exclusive vendor end is 25 December. Added read-only reconciliation and checked date enforcement using synthetic data. All 22 tests passed, including both historical replay tests. Nine manifest entries and 49 dependency pins verified. No official snapshot or performance evaluation. Separate approval of the full commit hash is pending.


## v0.2.1-strategy-frozen

Reproduced the two precision failures on v0.2.0-strategy-frozen and fixed historical reconciliation. Local tests passed 27/27, including both historical replays. With no local market files, 25 passed and the two replay tests skipped. Synthetic download, reconciliation and evaluation passed. All nine checksums and 49 dependency pins verified. The exact new commit still requires approval before real holdout access.

## Official holdout completed · 27 December 2026

Approved revision 776436080858833d71a7bff970df6572e711aedd ran exactly once for 1 January through 24 December 2026 after clean-tree, snapshot and reconciliation checks. Net −3.54%, final ₹96,464.24, maximum drawdown −4.52%, 25 closed trades, no recorded risk halts. The holdout has now been observed. Do not rerun or optimize on it.

FINAL_HOLDOUT_REPORT.md includes the official results, unresolved Reliance limitation and separate post-run diagnostics. Verified all six data hashes and four output hashes. All 27 tests passed. The existing dashboard displays Final holdout, and the new Official holdout page compares periods. No GitHub push. Pending owner review.

## Accepted final research release

The owner accepted the 2026 result. The portfolio ended at ₹96,464.24 (−3.54%). Preserve the frozen strategy and do not reuse the observed holdout for tuning. The published v0.3.0-holdout checkpoint already contains the official report and metadata. This follow-up adds aggregate monthly returns, existing post-run diagnostics and the three-window README comparison.

All 27 local tests passed. Verified 60 monthly returns, 124 trades, six input hashes, four official output hashes and all nine frozen manifest entries. The diagnostic CSVs were checked against the report and their saved baseline references. No rerun of the official evaluation. Keep vendor inputs, backups, daily series and ledgers private.

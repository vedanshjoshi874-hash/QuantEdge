# QuantEdge Development Instructions

## Project
Read PROJECT_CONTEXT.md for hackathon requirements,
architecture, previous results and current progress.

## Mandatory rules
- Continue the existing project. Do not rebuild from scratch.
- Preserve existing historical data and backups.
- Never use 2026 data for strategy optimization.
- Do not run the 2026 holdout without explicit approval.
- Prevent look-ahead bias and data leakage.
- Never fabricate backtest results.
- Use free libraries and data sources.
- Maintain exactly five factors in the final strategy.
- Preserve explainable trading decisions.
- Historical and simulated trading only.
- Keep code simple enough to explain in a live interview.
- Do not remove existing risk controls to improve returns.

## Development
- Use the existing Python virtual environment.
- Run tests using .venv/bin/python -m pytest -q.
- Fix failures introduced by your changes.
- Document important decisions and limitations in AI_LOG.md.
- Update PROGRESS.md after each major task.
- Do not push to GitHub or deploy without approval.

## Priorities
1. Strategy correctness
2. Backtesting validity
3. Risk management
4. Explainability
5. Professional dashboard
6. Documentation and submission readiness

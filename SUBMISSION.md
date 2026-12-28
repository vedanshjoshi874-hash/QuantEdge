# QuantEdge | Dumroo Hackathon 2026

QuantEdge explains how five daily stock signals translate into positions, costs and portfolio returns. The submission pairs a frozen trading strategy with a React interface for inspecting the evidence.

## Submission links

| Deliverable | Access |
|---|---|
| Live application | [QuantEdge React terminal](https://quantedge-terminal-nine.vercel.app/) |
| Backup application | [Streamlit dashboard](https://quantedge-vedansh.streamlit.app/) |
| Source and documentation | [GitHub · research/v2](https://github.com/vedanshjoshi874-hash/QuantEdge/tree/research/v2) |
| Reproducible application release | [v2.1.0-research-complete](https://github.com/vedanshjoshi874-hash/QuantEdge/tree/v2.1.0-research-complete) |
| Official strategy freeze | [v0.2.1-strategy-frozen](https://github.com/vedanshjoshi874-hash/QuantEdge/commit/776436080858833d71a7bff970df6572e711aedd) |
| Final presentation | [View the slides (PDF)](docs/QuantEdge_Final_Presentation.pdf) |
| Demo video | [Watch the demonstration on YouTube](https://youtu.be/nzSdbywg_Fc) |

## Three-minute walkthrough

1. **Portfolio** — Open the live app, leave **V1 · Official** selected and choose **2026 · Official holdout**. Check the ₹96,464.24 ending value, −3.54% return and −4.52% maximum drawdown. Compare the equity lines with the Nifty 50 and the passive five-stock basket. Switch to 2022–24 and 2025 to see how exposure changed.
2. **Strategy Lab** — Scroll to the 52 experimental configurations. Select **Portfolio construction** in the family filter. In development, 17 of 18 portfolios with a core hit the permanent drawdown halt in 2022. The following two flat years show the cost of remaining in cash.
3. **Research** — Review the five factors, the 30% weight on Relative Market Resilience and the audit record. The B07 removal and cost tests describe an experimental strategy. Use the [official V1 diagnostics](results/post_holdout_diagnostics/) for the frozen strategy.
4. **Backup** — If the React application is unavailable, open the Streamlit dashboard and select **Overview** with the official holdout. The [portfolio screenshot](docs/quantedge-portfolio.png) and [final report](FINAL_HOLDOUT_REPORT.md) are available directly in the repository.

The public applications use saved aggregate results. No credentials or vendor downloads are required. Historical candles, individual signals and trade ledgers stay local. The public Terminal workspace explains this restriction. Portfolio and Strategy Lab are the starting points for judging.

## Evidence and deliverables

| Review area | Files |
|---|---|
| Design, architecture and installation | [README](README.md) · [Frontend guide](frontend/README.md) |
| Official rules and selection | [Frozen configuration](results/research/candidate.json) · [Strategy review](STRATEGY_REVIEW.md) · [Methodology](RESEARCH.md) |
| Official evaluation | [Final report](FINAL_HOLDOUT_REPORT.md) · [Metrics](results/holdout/metrics.json) · [Monthly returns](results/holdout/monthly.csv) · [Run metadata](results/holdout/complete.json) |
| 30 strategy experiments | [Protocol](V2_RESEARCH_PLAN.md) · [Findings](V2_STRATEGY_REPORT.md) · [Results](v2/results/experiments.csv) |
| 22 portfolio experiments | [Protocol](V2_PORTFOLIO_PROTOCOL.md) · [Findings](V2_PORTFOLIO_RESEARCH.md) · [Results](v2/portfolio/results/) |
| Review and verification | [Independent AI review](INDEPENDENT_AUDIT.md) · [Pre-holdout checks](PRE_HOLDOUT_REVIEW.md) · [Frontend verification](frontend/VERIFICATION.md) · [AI disclosure](AI_LOG.md) |

## How to interpret the results

V1 trailed both benchmarks in all three windows. The 2025 window was diagnostic. The single official 2026 evaluation covered 1 January through 24 December. V2 experiments were designed after those results were known. They provide no independent confirmation of future performance.

Daily execution assumptions, a fixed universe and transaction costs affect the findings. The July 2023 Reliance demerger entitlement remains unresolved for both V1 and the basket. No speculative adjustment was applied.

For local verification, follow [Run locally](README.md#run-locally) and [Verify the release](README.md#verify-the-release). The public tests skip checks that require private histories. The official evaluation is closed and does not need to be repeated.

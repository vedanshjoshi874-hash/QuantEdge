# QuantEdge

**Research-driven. Risk-aware. Explainable.**

QuantEdge is a historical research terminal for Indian equities, built for the Dumroo Hackathon 2026. It connects a stock’s five-factor score to a trading decision, a risk budget and a portfolio outcome.

[Open the React terminal](https://quantedge-terminal-nine.vercel.app/) · [Streamlit backup](https://quantedge-vedansh.streamlit.app/) · [Judge’s guide](SUBMISSION.md) · [Final report](FINAL_HOLDOUT_REPORT.md)

[![QuantEdge React Portfolio showing the official 2026 return of −3.54%, equity against both benchmarks, drawdown and average allocation](docs/quantedge-portfolio.png)](https://quantedge-terminal-nine.vercel.app/)

*Public Portfolio view, 24 December 2026. The interface is V2. The official strategy is V1.*

## The question

A stock can rank highly and still be a poor trade after costs. A portfolio can avoid losses by holding cash and miss a rally for the same reason. How much of the result comes from selection, and how much from exposure?

QuantEdge tests a fixed universe of TCS, Reliance Industries, Larsen & Toubro, Titan and Sun Pharma. It records the reasons for entries and exits, charges both sides of each trade and compares the result with the Nifty 50 and a passive basket of the same stocks.

## Official results

**V1 lost ₹3,535.76 in the holdout and trailed both benchmarks in all three windows.** It invested only 17.26% of capital on average in 2026. In a separate cost diagnostic, removing all modeled trading fees still left a 2.26% loss.

| Metric | Development 2022–24 | Diagnostic 2025 | Official holdout 2026 |
|---|---:|---:|---:|
| Net return | 18.80% | 1.34% | −3.54% |
| Final value | ₹1,18,803.41 | ₹1,01,342.53 | ₹96,464.24 |
| Nifty 50 price return | 34.15% | 10.05% | −3.31% |
| Equal-weight basket | 51.75% | 7.74% | −0.17% |
| Maximum drawdown | −6.07% | −3.06% | −4.52% |
| Sharpe, zero hurdle | 1.11 | 0.34 | −0.93 |
| Win rate | 44% | 50% | 28% |
| Completed trades | 75 | 24 | 25 |
| Average invested | 31.45% | 28.45% | 17.26% |

Each window started with ₹1,00,000. Returns are cumulative over unequal periods. The 2025 results were known before the freeze. The official holdout ran once over 241 sessions from 1 January through 24 December 2026. Its dates had previously been checked for alignment. Performance was first evaluated after the freeze.

The Nifty price index excludes dividends. The basket bought whole shares with equal budgets, retained dividends and residual cash, and paid the same fees as V1. Public charts use month-end summaries. The drawdown statistic uses daily equity.

[Official metrics](results/holdout/metrics.json) · [Monthly returns](results/holdout/monthly.csv) · [Execution record](results/holdout/complete.json) · [Cost sensitivity](results/post_holdout_diagnostics/costs.csv)

## How a decision works

V1 combines five scores bounded between −100 and +100 using the [frozen weights](results/research/candidate.json).

| Factor | Weight | What it measures |
|---|---:|---|
| Trend | 10% | Separation between the 20- and 50-session exponential moving averages |
| Momentum | 20% | Relative strength index and 10-session price change |
| Volume confirmation | 20% | Volume above the prior 20-session median, signed by the price move |
| Volatility | 20% | Lower relative volatility scores higher, using the 126-session percentile of ATR divided by price |
| Relative Market Resilience | 30% | Stock performance relative to Nifty on falling market days |

**Relative Market Resilience** looks back 60 sessions and keeps only days when Nifty fell. With at least five such days, it averages the stock’s daily return minus the index return, converts the difference to basis points and clips it to ±100. A stock that loses less than the market can score positively. This may favor low-beta stocks.

At the close, a score **≥ 25** queues a purchase for a flat stock. A score **≤ 0** queues an exit for an existing position. Otherwise the strategy stays out or holds. Exits precede entries at the next open. Protective stops can execute intraday.

- Long only, whole shares, no leverage. Trading costs are 0.20% per side.
- At entry, the position is limited by available cash, 20% of equity and 1% planned risk including fees. The initial stop is two average true ranges below entry and trails upward.
- A 5% monthly loss pauses trading for the month. A 10% peak drawdown halts it for the rest of the window. Gaps can exceed planned losses.

[Methodology](RESEARCH.md) · [Strategy selection](STRATEGY_REVIEW.md) · [Python engine](engine.py)

## What the 52 experiments found

All V2 experiments are exploratory. Researchers already knew the 2025 and 2026 outcomes. No V2 configuration has a fresh holdout.

| Family | IDs | Count | Question |
|---|---|---:|---|
| Adaptive weighting | A01–A06 | 6 | Does changing weights with the Nifty regime help? |
| Relative strength rotation | B01–B08 | 8 | Does ranking eligible stocks improve allocation? |
| Trend following | C01–C08 | 8 | Do alternative exits retain profitable trends? |
| Hybrid | D01–D08 | 8 | Do adaptive weights and rotation work together? |
| Ranked portfolios | P01–P04 | 4 | Should the top two or three names rebalance fortnightly or monthly? |
| Core-satellite | P05–P16 | 12 | What happens with 40%, 60% or 80% core targets? |
| Exposure overlays | P17–P22 | 6 | Can market regimes or inverse-volatility sizing control losses? |

B07 improved development Sharpe from 1.11 to 1.31, but invested less capital than V1 and lagged both benchmarks. **17 of 18 portfolios with a core hit the permanent drawdown halt in 2022.** They remained in cash during the 2023–24 recovery. The best second-batch development return was 15.12% for P02. V1 remains the official strategy.

[First 30 experiments](V2_STRATEGY_REPORT.md) · [22 portfolio experiments](V2_PORTFOLIO_RESEARCH.md) · [First protocol](V2_RESEARCH_PLAN.md) · [Portfolio protocol](V2_PORTFOLIO_PROTOCOL.md)

## Architecture

```mermaid
flowchart LR
    D["Private daily prices and corporate actions"] --> F["Validated history and five factors"]
    F --> V["Frozen V1 simulation"]
    F --> X["Separate V2 experiments"]
    V --> A["Saved V1 summaries"]
    X --> B["Saved V2 summaries"]
    A --> S["Streamlit backup"]
    A --> E["Python aggregate export"]
    B --> E
    E --> R["React terminal on Vercel"]
    V --> L["Private ledgers and signals"]
    L --> T["Local terminal only"]
```

Python, pandas and NumPy handle research. The public React, TypeScript and Vite application uses TradingView Lightweight Charts and a static JSON export. The Streamlit backup uses Plotly. Neither public application requires a broker account or market data credentials.

| Path | Contents |
|---|---|
| [engine.py](engine.py), [holdout.py](holdout.py) | Frozen engine and controlled evaluation code |
| [results/](results/) | V1 aggregate results, fingerprints and diagnostics |
| [v2/](v2/) | Experimental strategies, portfolio study, saved summaries and exporters |
| [frontend/](frontend/) | React application, public data, build checks and deployment guide |
| [terminal.py](terminal.py), [terminal_data.py](terminal_data.py) | Streamlit entry point and saved-data reader |
| [tests/](tests/) | Execution, accounting, data integrity and dashboard tests |

## Run locally

Use Git, Node.js 22.12+ on the 22.x line and npm. Python 3.12 is needed for the research tools and Streamlit. These commands assume a POSIX shell.

```bash
git clone --branch research/v2 --single-branch https://github.com/vedanshjoshi874-hash/QuantEdge.git
cd QuantEdge
(cd frontend && npm ci && npm run dev)
```

Open the local address printed by Vite. The frontend reads [saved aggregate data](frontend/public/research.json) directly. It has no separate API server.

### Python backend and backup application

From the repository root, use a second terminal.

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
QUANTEDGE_PUBLIC=1 .venv/bin/python -m streamlit run terminal.py --server.address 127.0.0.1
```

### Verify the release

```bash
(cd frontend && npm run build && npm test)
.venv/bin/python -m pytest -q -rs
sha256sum -c results/research/manifest.sha256
sha256sum -c v2/protocol.sha256
sha256sum -c v2/portfolio/protocol.sha256
```

Use GNU Coreutils for the checksum commands. A public checkout skips tests requiring private histories. Use the [verification report](frontend/VERIFICATION.md) and [frontend guide](frontend/README.md) for browser tests and authorized local data access. The official holdout is closed. Verifying the saved outputs requires no new evaluation.

## Review and limitations

Claude’s independent AI review identified problems with data isolation, exit attribution and historical reconciliation. The team separated snapshots, preserved queued exit reasons and fixed a timestamp precision mismatch. Synthetic tests confirmed that changed dates, prices and dividends still fail reconciliation. The official run used [the frozen revision](https://github.com/vedanshjoshi874-hash/QuantEdge/commit/776436080858833d71a7bff970df6572e711aedd).

**Reliance corporate action.** V1 and the basket held Reliance during the July 2023 Jio Financial Services demerger. The separate entitlement could not be reconciled reliably with rebased prices. The direction and magnitude of any development-period bias remain unknown.

The fixed universe can introduce selection bias. Related configurations can overstate robustness. Factor removal changes other weights and cannot establish causality. Daily bars cannot capture exact intraday execution. Historical simulations provide no guarantee of future performance.

**AI disclosure.** OpenAI tools assisted with implementation, testing, analysis and documentation. Claude reviewed the research infrastructure. The project owner approved the frozen configuration and accepted the reported limitations. The team rejected unverified corporate-action credits and further tuning based on observed outcomes.

[Independent review](INDEPENDENT_AUDIT.md) · [Pre-holdout checks](PRE_HOLDOUT_REVIEW.md) · [AI log](AI_LOG.md) · [V2 progress](V2_PROGRESS.md)

**Submission materials** · [Final presentation (PDF)](docs/QuantEdge_Final_Presentation.pdf) · [Demo video (YouTube)](https://youtu.be/nzSdbywg_Fc)

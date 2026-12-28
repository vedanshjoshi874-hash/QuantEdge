# QuantEdge React verification

Verified the research/v2 release v2.1.0-research-complete based on f1d5c13. V1 is the official default. V2 research is closed for the hackathon. The portfolio comparison uses the saved second-batch results. No new search or official evaluation was run.

| Check | Result |
|---|---|
| Python | 51 passed in 93.31 seconds, no skips |
| TypeScript and Vite | Passed in workspace and isolated frontend-only build with clean offline npm install |
| Production inspection | npm test passed. Both builds byte-identical, only HTML, JS, CSS and research.json |
| Browser | 40 workspace checks passed across five pages, two modes, two themes and two viewport sizes |
| Public data | 52 V2 configurations plus V1 in three windows, 17 of 18 core portfolios halted in 2022 |
| Chart reconciliation | 15 local histories, 30,725 stock-session rows, prices, volume, EMA, ATR, factor totals, dates, equity, benchmark and drawdown checks passed |
| Risk and markers | Verified sizing and fee-inclusive risk on 686 BUY observations. Checked 680 round trips for next-open entry price and exit within the session range |
| Official metrics | Nine metrics in each V1 period matched saved reports within 1e−9. All nine frozen manifest entries passed |
| Source integrity | V1 source and evaluation artifacts, V2 experiment engine and first-batch results unchanged. Both V2 protocol checks passed |

The public and local smoke tests used Chrome at 1440×930 and 390×930. They checked navigation, theme switching, period totals, family filtering, date selection and chart-to-signal agreement where history exists. The public run made no private history requests. The static build was checked against an explicit file list, private field exclusions and the public report. Private JSON stays in ignored v2/private. No Vercel deployment was performed.

Official V1 returned +18.80% in development, +1.34% in diagnostic validation and −3.54% in the official 2026 window. Its negative result and unresolved Reliance/JFSL entitlement remain disclosed. No later V2 comparison is an independent holdout.

Coverage limits include emulated mobile widths, no physical-device tests and no hosted preview. Monthly public curves can miss daily troughs. The 22 portfolio experiments have saved period and annual summaries only. Verification reconciles displayed values with saved records and does not independently establish economic validity. See [frontend instructions](README.md) for reproduction and deployment.

# QuantEdge V2 workspace

Independent React, TypeScript and Vite application. Run from frontend with Node 22.12+ and npm.

```sh
npm ci
npm run dev
npm run build
npm run preview -- --port 4217
```

The default build reads only public/research.json and opens Portfolio. Deploy only frontend/dist as a static directory, with frontend as the build root and npm ci followed by npm run build. No API token, Python server or Streamlit change is required. Never upload the repository workspace or private directory as a deployment bundle. No deployment has been made.

## Authorized local history

From the repository root with the Python environment, original date-aligned private inputs and saved V1 artifacts available, run the following.

```sh
.venv/bin/python -m v2.export --private
cd frontend
npm run local -- --port 5217
```

Open http://127.0.0.1:5217 on the same computer. Do not tunnel or forward this port. The local middleware serves only the V2 family files from ignored v2/private. Existing exports can be reused. The exporter verifies the source lock and checks V2 return and trade counts for four representatives across three periods. It never invokes the V1 holdout. Without --private the exporter only packages saved aggregate tables and requires no raw market files.

The terminal opens at the last BUY signal in the selected period to illustrate a historical decision. Use the session controls for earlier observations or End for the final date. Search by symbol or company. Chart ranges change the visible daily window. Fill markers use simulated executions through the selected date. Orders can be skipped and indicative plans can differ from fills. Portfolio and Strategy Lab always cover their full named windows. Daily allocation, detailed trades and stock-level history are local only. The public equity lines compound saved monthly returns and label calendar month ends, capped at the evaluation cutoff. Daily maximum drawdown can exceed sampled drawdown.

## Verification

Run npm run build for strict type checks and bundling. With both preview and local servers on the ports above and private files present, run the optional smoke test using an external Playwright installation and Chrome. For example on Linux from frontend:

```sh
tools=$(mktemp -d)
npm install --prefix "$tools" playwright-core
NODE_PATH="$tools/node_modules" CHROME=/usr/bin/google-chrome node smoke.cjs
```

The test exercises both modes, five workspaces, 1440 and 390 pixel viewports, session and range changes, all three B07 portfolio totals and dark mode switching. The Python suite separately verifies all aggregate endpoints. Browser emulation does not cover physical touch devices.

The watchlist and linked chart draw on interaction conventions in [Kite](https://kite.trade/docs/kite/marketwatch/) and [TradingView](https://www.tradingview.com/support/solutions/43000745825-mastering-the-tradingview-watchlists/). Other interface references include [Dhan](https://dhan.co/tradingview/), [Groww](https://groww.in/charts) and [Linear](https://linear.app/changelog/2021-03-25-keyboard-shortcuts-help). Charts use TradingView Lightweight Charts™ v5.0.9, copyright 2025 TradingView, Inc., under Apache 2.0.

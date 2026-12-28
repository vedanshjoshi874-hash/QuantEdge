# QuantEdge React research terminal

The React interface defaults to the official V1 strategy. Its 2025 period is diagnostic and its independently evaluated 2026 holdout ended December 24 at −3.54%. The V2 name identifies the interface version. All 52 V2 strategies are experimental and both later years were already known.

## Public application

Use Node 22.12+ within Node 22 and npm. Run from the repository root.

```sh
cd frontend
npm ci
npm run build
npm test
npm run preview -- --port 4217
```

Open http://127.0.0.1:4217 for the static public preview. Use npm run dev for local UI development. Only public/research.json supplies data. Portfolio opens first. Public equity and reference lines compound saved monthly returns on calendar month ends capped at the cutoff. The monthly drawdown chart can miss daily lows, so the daily maximum drawdown KPI comes directly from the period report. Detailed trades, daily allocation and stock charts require authorized local files.

Strategy Lab always includes V1, Nifty 50, the equal-weight basket, the 30 original research configurations and 22 portfolio experiments. The global strategy menu covers V1 and the four experimental representatives with detailed histories. Use the experiment family filter to view P01–P22. Annual columns stay fixed. Period metrics follow the window selector. Benchmark differences are percentage points. Dashes indicate unavailable fields. Portfolio experiments have no saved monthly returns, stock histories or trade-level metrics.

17 of 18 core-satellite portfolios halted permanently in 2022. Their flat 2023 and 2024 results reflect cash after liquidation. The later windows reset independently. Staged reductions and criteria for re-entry are future research questions. Neither has been tested or added to the trading rules.

## Authorized local history

From the repository root with the original local market snapshots and saved V1 ledgers, signals and equity histories available, run

```sh
.venv/bin/python -m v2.official_view
cd frontend
npm run local -- --port 5217
```

Open http://127.0.0.1:5217 on the same machine. Keep this server on loopback without tunneling. The adapter reads V1 artifacts and constructs display fields from saved fills and indicators. It does not run a backtest. Existing A05, B07, C08 and D06 exports remain reusable. All local files stay under ignored v2/private outside the frontend. Missing or misaligned history falls back to summaries. To refresh public summaries from existing CSVs use .venv/bin/python -m v2.export from the repository root.

The terminal opens at the last archived BUY signal. Click an earlier candle or use session controls to move the watchlist, chart, positions, signals and completed trades together. Hover previews a candle. Entry and exit markers are simulated fills through the selected session. The close-based sizing estimate considers each signal separately. It uses the smallest of available cash, a 20% stock allocation and a 1% risk budget, whole shares, two ATR stop distance and 20 bps per side. Gaps, competing orders and slot limits can change actual fills. The final open accepts no new entries.

## Tests

The root Python suite checks saved reports and conditionally tests local histories. Run .venv/bin/python -m pytest -q. Frontend npm test inspects the production output after npm run build. For browser coverage, run the two servers above in separate terminals. From frontend with Chrome installed, use

```sh
tools=$(mktemp -d)
npm install --prefix "$tools" playwright-core@1.66.1
NODE_PATH="$tools/node_modules" CHROME=/usr/bin/google-chrome npm run smoke
```

The browser checks exercise five workspaces, public and local modes, both themes, 1440×930 and 390×930 viewports. They require the local exports. Viewport emulation does not replace physical touch-device testing.

## Reproduce the release

Use the release tag for a clean build without private history. After the tag is available on GitHub, run these commands from outside the working copy.

```sh
git clone --branch v2.1.0-research-complete --single-branch https://github.com/vedanshjoshi874-hash/QuantEdge.git quantedge-release
cd quantedge-release/frontend
npm ci
npm run build
npm test
```

Only the four files in dist are served. The public build requires no Python environment or private exports. See [release verification](VERIFICATION.md).

## Separate Vercel deployment after approval

Use a new Vercel project dedicated to this interface. From the repository root, run the following only when ready to create a remote preview.

```sh
cd frontend
npm ci
npm run build
npm test
npx vercel@latest login
npx vercel@latest link
npx vercel@latest deploy
```

At link time select your account or team, create a new project such as quantedge-research-terminal and use ./ as the directory because the shell is already inside frontend. Select Vite, Node 22.x, installation npm ci, build npm run build && npm test, output dist. These commands are in vercel.json. Leave environment variables empty. Keep private histories outside this directory. Do not link the existing Streamlit application. For Git import use research/v2 with frontend as the root directory. Keep the production branch for this separate Vercel project on research/v2. The existing Streamlit project continues to use main.

Check the preview for the V1 default, official −3.54% result, 52 experiments, aggregate-only Terminal message and no private network requests. For a separately approved production release from the same unchanged frontend directory run

```sh
npx vercel@latest deploy --prod
```

See [Vercel Vite configuration](https://vercel.com/docs/frameworks/frontend/vite) and [Vercel CLI deployment](https://vercel.com/docs/cli/deploy). No Python service, secrets, backend or route rewrites are required.

The watchlist and linked chart draw on interaction conventions in [Kite](https://kite.trade/docs/kite/marketwatch/) and [TradingView](https://www.tradingview.com/support/solutions/43000745825-mastering-the-tradingview-watchlists/). Other interface references include [Dhan](https://dhan.co/tradingview/), [Groww](https://groww.in/charts) and [Linear](https://linear.app/changelog/2021-03-25-keyboard-shortcuts-help). Charts use TradingView Lightweight Charts™ v5.0.9, copyright 2025 TradingView, Inc., under Apache 2.0.

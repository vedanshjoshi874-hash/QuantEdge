import { useEffect, useMemo, useState, type ReactNode } from "react";
import { createRoot } from "react-dom/client";
import {
  ChartCandlestick,
  Wallet,
  SlidersHorizontal,
  BookOpen,
  Settings,
  Sun,
  Moon,
  Search,
  ChevronLeft,
  ChevronRight,
} from "lucide-react";
import { StockChart, PortfolioChart } from "./Chart";
import {
  names,
  periods,
  family,
  label,
  short,
  val,
  pct,
  money,
  tone,
  actionColor,
  type PrivateData,
  type Report,
  type Row,
} from "./data";
import "./style.css";
declare const __PRIVATE__: boolean;
const tabs = ["Terminal", "Portfolio", "Strategy Lab", "Research", "Settings"];
const icons = [ChartCandlestick, Wallet, SlidersHorizontal, BookOpen, Settings];
const ret = (x: number) => <span className={tone(x)}>{pct(x)}</span>;
function Table({ cols, rows }: { cols: string[]; rows: ReactNode[][] }) {
  return (
    <div className="scroll">
      <table>
        <thead>
          <tr>
            {cols.map((c) => (
              <th key={c}>{c}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={i}>
              {r.map((x, j) => (
                <td key={j}>{x}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
      {!rows.length && <p>No matching records in this interval.</p>}
    </div>
  );
}
function Trades({ rows }: { rows: Row[] }) {
  return (
    <Table
      cols={[
        "Symbol",
        "Entry",
        "Exit",
        "Qty",
        "Buy ₹",
        "Sell ₹",
        "Net P&L",
        "Sessions",
        "Entry rationale",
        "Exit reason",
      ]}
      rows={rows
        .slice()
        .reverse()
        .map((t) => [
          short(t.symbol),
          t.entry,
          t.exit,
          t.qty,
          val(t.price),
          val(t.fill),
          <span className={tone(t.pnl)}>{money(t.pnl)}</span>,
          t.sessions,
          t.basis,
          t.why,
        ])}
    />
  );
}
function Desk({
  data,
  dark,
  report,
}: {
  data: PrivateData;
  dark: boolean;
  report: Report;
}) {
  const { curve, series, trades } = data;
  const initial = useMemo(
    () =>
      Math.max(
        0,
        curve.findLastIndex((_, i) =>
          Object.values(series).some((a) => a[i].action === "BUY"),
        ),
      ),
    [data],
  );
  const [i, set] = useState(initial),
    [sym, pick] = useState(
      Object.keys(series).find((s) => series[s][initial].action === "BUY") ||
        Object.keys(series)[0],
    );
  const [query, search] = useState(""),
    [tab, change] = useState(1);
  const rows = Object.values(series).map((a) => a[i]),
    s = series[sym][i],
    buy = s.action === "BUY" && i < curve.length - 2;
  const bars = useMemo(() => series[sym].slice(0, i + 1), [data, sym, i]);
  const fills = useMemo(
    () => trades.filter((t) => t.symbol === sym),
    [data, sym],
  );
  const positions = rows.filter((x) => x.qty);
  return (
    <>
      <div className="datebar">
        <b>Historical close</b>
        <button
          aria-label="Previous session"
          disabled={!i}
          onClick={() => set(i - 1)}
        >
          <ChevronLeft />
        </button>
        <select
          aria-label="Session"
          value={i}
          onChange={(e) => set(+e.target.value)}
        >
          {curve.map((c, j) => (
            <option value={j} key={j}>
              {c.date}
            </option>
          ))}
        </select>
        <button
          aria-label="Next session"
          disabled={i === curve.length - 1}
          onClick={() => set(i + 1)}
        >
          <ChevronRight />
        </button>
        <button onClick={() => set(initial)}>Last buy signal</button>
        <button onClick={() => set(curve.length - 1)}>End</button>
        <span className="push">Nifty regime · {s.regime}</span>
      </div>
      <div className="desk">
        <aside>
          <h3>
            Watchlist <small> NSE · 5</small>
          </h3>
          <label>
            <Search />
            <input
              placeholder="Search stocks"
              value={query}
              onChange={(e) => search(e.target.value)}
            />
          </label>
          {rows
            .filter((x) =>
              (x.symbol + names[x.symbol])
                .toLowerCase()
                .includes(query.toLowerCase()),
            )
            .map((x) => (
              <button
                className={"stock " + (x.symbol === sym ? "chosen" : "")}
                onClick={() => pick(x.symbol)}
                key={x.symbol}
              >
                <b>{short(x.symbol)}</b>
                <b>{val(x.Close)}</b>
                <small>
                  Score {val(x.score, 1)} ·{" "}
                  <strong className={actionColor(x.action)}>{x.action}</strong>
                </small>
                <span className={tone(x.change)}>{pct(x.change)}</span>
              </button>
            ))}
        </aside>
        <section className="plot">
          <div className="quote">
            <b>{short(sym)}</b>
            <span>{names[sym]}</span>
            <b className="push">{money(s.Close)}</b>
            {ret(s.change)}
          </div>
          <StockChart onSession={set} data={bars} trades={fills} dark={dark} />
        </section>
        <aside>
          <h3>
            Decision <small>Close signal</small>
          </h3>
          <div className="decision">
            <strong className={actionColor(s.action)}>{s.action}</strong>
            <b>
              {val(s.score, 2)} <small>/ 100</small>
            </b>
          </div>
          <p>{s.reason}</p>
          <div className="factor">
            <small>Factor</small>
            <small>Raw</small>
            <small>Weight</small>
            <small>Points</small>
          </div>
          {report.factors.map((k) => {
            const n = s[k] * s.weights[k];
            return (
              <div key={k} className="factor">
                {label[k]}
                <span>{val(s[k], 1)}</span>
                <span>{val(s.weights[k] * 100, 0)}%</span>
                <span className={tone(n)}>
                  {val(n, 2)}
                  <i
                    style={{
                      width: Math.abs(n) * 1.25 + "%",
                      left: 50 + Math.min(n, 0) * 1.25 + "%",
                    }}
                  />
                </span>
              </div>
            );
          })}
          <h3>
            {buy ? "Indicative sizing" : "Position"}
            <small>{s.qty ? "Long" : "Flat"}</small>
          </h3>
          <dl>
            <dt>Shares {buy ? "planned" : "held"}</dt>
            <dd>{buy ? s.plan : s.qty}</dd>
            <dt>ATR</dt>
            <dd>{money(s.atr)}</dd>
            <dt>{buy ? "Estimated stop" : "Active stop"}</dt>
            <dd>{money(buy ? s.Close - 2 * s.atr : s.stop)}</dd>
            <dt>Planned risk</dt>
            <dd>{money(s.risk)}</dd>
          </dl>
          <p>
            {buy
              ? "Standalone close estimate including fees. Cash and slots at the next open determine fills."
              : s.action === "BUY"
                ? "No entry at or beyond the final open."
                : "Orders follow the next open. Protective stops can execute intraday."}
          </p>
        </aside>
      </div>
      <section>
        <div className="tools">
          {[
            "Positions (" + positions.length + ")",
            "Trade history",
            "Signals · " + short(sym),
          ].map((x, j) => (
            <button
              key={j}
              className={tab === j ? "active" : ""}
              onClick={() => change(j)}
            >
              {x}
            </button>
          ))}
        </div>
        {tab === 0 ? (
          <Table
            cols={["Symbol", "Qty", "Value", "Stop", "Decision", "Explanation"]}
            rows={positions.map((x) => [
              short(x.symbol),
              x.qty,
              money(x.qty * x.Close),
              money(x.stop),
              x.action,
              x.reason,
            ])}
          />
        ) : tab === 1 ? (
          <Trades rows={trades.filter((t) => t.exit <= s.date)} />
        ) : (
          <Table
            cols={[
              "Session",
              "Action",
              "Score",
              "Regime",
              "Shares held",
              "Explanation",
            ]}
            rows={bars
              .slice()
              .reverse()
              .map((x) => [
                x.date,
                x.action,
                val(x.score),
                x.regime,
                x.qty,
                x.reason,
              ])}
          />
        )}
      </section>
    </>
  );
}
function monthly(r: Report, id: string, period: string) {
  const ref: Row[] = (r as any)[period];
  let equity = 100000,
    benchmark = equity,
    equal_weight = equity,
    peak = equity;
  return ref.map((x) => {
    equity *= 1 + r.monthly.find((y) => y.id === id && y.month === x.date)!.net;
    benchmark *= 1 + x.benchmark;
    equal_weight *= 1 + x.equal_weight;
    peak = Math.max(peak, equity);
    const date = new Date(Date.UTC(+x.date.slice(0, 4), +x.date.slice(5), 0))
      .toISOString()
      .slice(0, 10);
    return {
      date: date > r.config[period][1] ? r.config[period][1] : date,
      equity,
      benchmark,
      equal_weight,
      drawdown: equity / peak - 1,
    };
  });
}
function HaltNote() {
  return (
    <>
      <h3>Portfolio risk · development</h3>
      <p>
        17 of 18 core-satellite portfolios triggered the permanent 10% drawdown
        halt during 2022. They stayed in cash through 2024 and missed the
        recovery. Zero returns reflect the halt. Later windows restarted in
        cash.
      </p>
      <p>
        The 20% stock cap limits two-name targets to 40% and three-name targets
        to 60%. Results depend on the order of losses, the fixed universe and
        transaction costs. Future independent studies could test staged exposure
        reductions and explicit re-entry criteria on new data. These changes
        remain untested.
      </p>
    </>
  );
}

function Lab({ r, period, list }: { r: Report; period: string; list: Row[] }) {
  const [group, filter] = useState("All");
  const p = r.portfolio;
  const detail = new Map(p[period].map((x) => [x.id, x]));
  const years = ["2022", "2023", "2024", "2025", "2026"];
  const first: Row[] = list
    .filter((x) => x.id !== "V1")
    .map((x) => ({
      ...x,
      name: family[x.id[0]],
      annual: r.annual.filter((y) => y.id === x.id).map((y) => y.equity),
    }));
  const second = p.grid.map((x) => ({
    ...detail.get(x.id),
    id: x.id,
    name: [
      x.core ? val(x.core * 100, 0) + "% core" : "Ranked",
      "top " + x.count,
      x.schedule === "F" ? "10 sessions" : "Monthly",
      x.mode,
    ].join(" · "),
    annual: years.map(
      (y) =>
        p[
          +y < 2025
            ? "development"
            : y === "2025"
              ? "validation"
              : "retrospective"
        ].find((t) => t.id === x.id)![y],
    ),
  }));
  const rows: Row[] = [...first, ...second].filter(
    (x) => group === "All" || x.id[0] === group,
  );
  const ref = detail.get("V1")!;
  const compare = (x: Row, annual: number[], name: string) => [
    name,
    ret(x.net),
    ret(x.net - ref.net),
    ret(x.net - detail.get("Nifty")!.net),
    ret(x.net - detail.get("Basket")!.net),
    pct(x.dd),
    val(x.sharpe),
    val(100 * x.invested) + "%",
    ...annual.map(ret),
    val(x.pf),
    x.trades ?? "—",
    val(detail.get(x.id)?.turnover),
    money(detail.get(x.id)?.fees),
    x.halt_days ?? "—",
  ];
  const columns = [
    "Rule",
    "Net",
    "vs V1",
    "vs Nifty",
    "vs basket",
    "Max DD",
    "Sharpe",
    "Invested",
    ...years,
    "PF",
    "Trades",
    "Turn ×",
    "Fees",
    "Halt days",
  ];
  return (
    <>
      <h3>Annual comparison · official V1 and benchmarks</h3>
      <Table
        cols={columns}
        rows={["V1", "Nifty", "Basket"].map((k) =>
          compare(
            {
              ...detail.get(k),
              ...(k === "V1" ? list.find((x) => x.id === k) : {}),
            },
            years.map(
              (y) =>
                p[
                  +y < 2025
                    ? "development"
                    : y === "2025"
                      ? "validation"
                      : "retrospective"
                ].find((t) => t.id === k)![y],
            ),
            k === "V1"
              ? "V1 · Official"
              : k === "Nifty"
                ? "Nifty 50"
                : "Equal-weight basket",
          ),
        )}
      />
      <h3>
        52 experimental configurations · {periods[period]}
        <select
          aria-label="Experiment family"
          value={group}
          onChange={(e) => filter(e.target.value)}
        >
          {Object.entries({
            All: "All experiments",
            A: "Adaptive",
            B: "Rotation",
            C: "Trend following",
            D: "Hybrid",
            P: "Portfolio construction",
          }).map(([key, title]) => (
            <option value={key} key={key}>
              {title}
            </option>
          ))}
        </select>
      </h3>
      <p>
        Net and risk metrics follow the selected period. Annual columns stay
        fixed. Differences are percentage points. Turnover includes purchases
        and sales. A dash means the metric was unavailable. Portfolio
        experiments have period and annual summaries only.
      </p>
      <div data-testid="experiments">
        <Table
          cols={columns}
          rows={rows.map((x) => compare(x, x.annual, x.id + " · " + x.name))}
        />
      </div>
      <HaltNote />
    </>
  );
}

function App({ r }: { r: Report }) {
  const [page, go] = useState(__PRIVATE__ ? 0 : 1),
    [dark, theme] = useState(localStorage.theme === "dark");
  const [id, choose] = useState("V1"),
    [period, select] = useState("development");
  const [file, load] = useState<{ key: string; data?: PrivateData }>();
  const windows: Record<string, string> =
    id === "V1"
      ? {
          ...periods,
          validation: "2025 · Diagnostic validation",
          retrospective: "2026 · Official holdout",
        }
      : periods;
  const key = period + "-" + id;
  const d = file?.key === key ? file.data : undefined;
  useEffect(() => {
    if (!__PRIVATE__) return;
    let live = true;
    fetch("./local/" + key + ".json")
      .then((a) => a.json())
      .then((data) => {
        if (
          !data.curve?.length ||
          !Array.isArray(data.trades) ||
          !Object.keys(names).every((symbol) => {
            const rows = data.series?.[symbol];
            return (
              rows?.length === data.curve.length &&
              rows.every(
                (x: Row, i: number) =>
                  x.date === data.curve[i].date &&
                  x.symbol === symbol &&
                  (!i || x.date > rows[i - 1].date),
              )
            );
          })
        )
          throw Error("Misaligned local history");
        if (live) load({ key, data });
      })
      .catch(() => {
        if (live) load({ key });
      });
    return () => {
      live = false;
    };
  }, [key]);
  const curve = useMemo(() => d?.curve ?? monthly(r, id, period), [key, d]);
  const reps = ["V1", ...Object.values(r.lock.families)];
  const list = r.experiments.filter((x) => x.window === period),
    m = list.find((x) => x.id === id)!,
    rule = r.rules[id];
  const toggle = () => {
    localStorage.theme = dark ? "light" : "dark";
    theme(!dark);
  };
  const months = (
    <>
      <h3>Monthly returns · {windows[period]}</h3>
      <Table
        cols={[
          "Rule",
          "Year",
          ..."Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(" "),
        ]}
        rows={(page === 2 ? reps : [id]).flatMap((k) =>
          r.annual
            .filter(
              (x) =>
                x.id === k &&
                x.year >= +r.config[period][0].slice(0, 4) &&
                x.year <= +r.config[period][1].slice(0, 4),
            )
            .map((x) => [
              k,
              x.year,
              ...Array.from({ length: 12 }, (_, j) =>
                ret(
                  r.monthly.find(
                    (y) =>
                      y.id === k &&
                      y.month === x.year + "-" + String(j + 1).padStart(2, "0"),
                  )?.net,
                ),
              ),
            ]),
        )}
      />
    </>
  );
  return (
    <main className={dark ? "dark" : ""}>
      <header>
        <div className="brand">
          <i />
          QuantEdge <small>V2</small>
        </div>
        <nav>
          {tabs.map((t, i) => {
            const Icon = icons[i];
            return (
              <button
                key={i}
                className={page === i ? "selected" : ""}
                onClick={() => go(i)}
              >
                <Icon />
                {t}
              </button>
            );
          })}
        </nav>
        <small className="push">
          {d ? "Local history" : "Public aggregates"}
        </small>
        <button aria-label="Toggle theme" onClick={toggle}>
          {dark ? <Sun /> : <Moon />}
        </button>
      </header>
      <div className="bar">
        <b>{id === "V1" ? "Official strategy" : "V2 · Experimental"}</b>
        <select
          aria-label="Strategy"
          value={id}
          onChange={(e) => choose(e.target.value)}
        >
          {reps.map((k) => (
            <option key={k} value={k}>
              {k} · {k === "V1" ? "Official" : family[k[0]]}
            </option>
          ))}
        </select>
        <select
          aria-label="Window"
          value={period}
          onChange={(e) => select(e.target.value)}
        >
          {Object.entries(windows).map(([k, v]) => (
            <option key={k} value={k}>
              {v}
            </option>
          ))}
        </select>
        <small className="push">
          Historical simulation · INR · 20 bps per side
        </small>
      </div>
      {page === 0 &&
        (d ? (
          <Desk key={key} data={d} dark={dark} report={r} />
        ) : (
          <article>
            <h2>Historical terminal</h2>
            <p>{Object.keys(names).map(short).join("  /  ")}</p>
            <p>
              {__PRIVATE__ && file?.key !== key
                ? "Loading local records…"
                : "Prices, decisions and trades require private local history. See Settings for access instructions."}
            </p>
            <button className="active" onClick={() => go(2)}>
              Compare saved strategies →
            </button>
          </article>
        ))}
      {page === 1 && (
        <section>
          <div className="metrics">
            {Object.entries({
              "Ending value": money(curve.at(-1)!.equity),
              "Net return": ret(m.net),
              "Nifty 50": ret(m.nifty),
              Basket: ret(m.basket),
              "Max DD · daily": ret(m.dd),
              Sharpe: val(m.sharpe),
              Trades: m.trades,
            }).map(([k, v]) => (
              <div key={k}>
                <small>{k}</small>
                <b>{v}</b>
              </div>
            ))}
          </div>
          <h3>
            Portfolio equity · {id}{" "}
            <small>{d ? "Daily" : "Month-end"} · ₹1,00,000 initial</small>
          </h3>
          <PortfolioChart rows={curve} dark={dark} />
          <h3>
            Drawdown{" "}
            <small>
              {d ? "Daily" : "Month-end observations only"} · daily trough{" "}
              {m.trough}
            </small>
          </h3>
          <PortfolioChart rows={curve} dark={dark} draw />
          <h3>
            Average allocation{" "}
            <small>
              Invested {val(m.invested * 100)}% · Cash{" "}
              {val(100 - 100 * m.invested)}%
            </small>
          </h3>
          <div className="allocation">
            <div style={{ width: m.invested * 100 + "%" }} />
          </div>
          {d && (
            <p>
              Final invested{" "}
              {money(curve.at(-1)!.equity - d.curve.at(-1)!.cash)} · Cash{" "}
              {money(d.curve.at(-1)!.cash)} after liquidation
            </p>
          )}
          {d && (
            <details>
              <summary>Daily allocation history</summary>
              <Table
                cols={[
                  "Session",
                  "Equity",
                  "Invested",
                  "Cash",
                  "Positions",
                  "Risk state",
                ]}
                rows={d.curve
                  .slice()
                  .reverse()
                  .map((x) => [
                    x.date,
                    money(x.equity),
                    money(x.equity - x.cash),
                    money(x.cash),
                    x.positions,
                    x.risk_halt
                      ? "Drawdown halt"
                      : x.monthly_halt
                        ? "Monthly halt"
                        : "Normal",
                  ])}
              />
            </details>
          )}
          {months}
          <h3>Completed trades</h3>
          {d ? (
            <Trades rows={d.trades} />
          ) : (
            <p>Trade-level records are available locally only.</p>
          )}
        </section>
      )}
      {page === 2 && (
        <section>
          <h3>
            Official V1 and experimental representatives ·{" "}
            {periods[period].split(" · ")[0]}
          </h3>
          <p>
            Nifty 50 {pct(m.nifty)} · Equal weight {pct(m.basket)} · All V2
            comparisons after 2024 are retrospective. Only V1 has an official
            2026 holdout.
          </p>
          <Table
            cols={[
              "Strategy",
              "Net",
              "vs Nifty",
              "vs basket",
              "Max DD",
              "Sharpe",
              "Profit factor",
              "Trades",
              "Win rate",
              "Invested",
            ]}
            rows={list
              .filter((x) => reps.includes(x.id))
              .map((x) => [
                x.id === "V1"
                  ? "V1 · Official"
                  : x.id + " · " + family[x.id[0]],
                ret(x.net),
                ret(x.gap),
                ret(x.net - x.basket),
                pct(x.dd),
                val(x.sharpe),
                val(x.pf),
                x.trades,
                pct(x.win),
                pct(x.invested),
              ])}
          />
          {months}
          <Lab r={r} period={period} list={list} />
        </section>
      )}
      {page === 3 && (
        <article>
          <h2>Research record</h2>
          <p>
            V1 official 2026 holdout{" "}
            {pct(
              r.experiments.find(
                (x) => x.id === "V1" && x.window === "retrospective",
              )!.net,
            )}
            . The independent review led to calendar, provenance, exit
            attribution and timestamp precision checks before freezing V1. Its
            holdout stays closed.
          </p>
          <h3>
            {id} · {family[id[0]]}
          </h3>
          <p>
            {rule.profile} weights · buy ≥ {rule.entry} · {rule.exit} exit ·{" "}
            {rule.slots} slots · review every {rule.review} session(s) ·
            rotation minimum {rule.age}. Initial stop 2 ATR, risk budget 1%,
            allocation cap 20%. B and D prioritise relative strength within
            score bands. V1 and the four experimental representatives exit at a
            score of zero or lower. Adaptive exits tighten the trail to 1.5 ATR
            in bear regimes.
          </p>
          <p>
            EMA trend, RSI and rate of change, signed volume, inverse volatility
            and Relative Market Resilience. Resilience averages stock minus
            Nifty returns on down days over 60 sessions, requires five declines
            and clips basis points to ±100. This can favour low beta. Nifty
            trend and volatility determine adaptive weights.
          </p>
          <Table
            cols={[
              "Factor",
              ...(rule.profile === "static"
                ? ["Static"]
                : ["Bull", "Sideways", "Bear"]),
            ]}
            rows={r.factors.map((k, i) => [
              label[k],
              ...(rule.profile === "static"
                ? [r.config.weights.static]
                : Object.values(r.config.weights[rule.profile])
              ).map((a: any) => a[i] + "%"),
            ])}
          />
          <HaltNote />
          <h3>B07 · experimental development diagnostics</h3>
          <Table
            cols={["Factor", "Raw SD", "Weighted SD", "Mean points on BUY"]}
            rows={r.contributions.map((x) => [
              label[x.factor],
              val(x.raw_sd),
              val(x.weighted_sd),
              val(x.mean_buy),
            ])}
          />
          <p>
            No rule met the substantial improvement criterion. Rotation improved
            development Sharpe but lagged both benchmarks and invested less
            capital than V1. Removing factors redistributes weight, so
            differences cannot isolate causality.
          </p>
          <Table
            cols={["Removed", "Cost / side", "Net", "Max DD", "Sharpe"]}
            rows={r.diagnostics.map((x) => [
              label[x.removed] || "None",
              x.bps + " bps",
              ret(x.net),
              pct(x.dd),
              val(x.sharpe),
            ])}
          />
          <p>
            Fixed universe, correlated trials, daily fill assumptions and
            unresolved July 2023 Reliance / JFSL entitlement can bias returns.
            No V2 year is a new holdout.
          </p>
        </article>
      )}
      {page === 4 && (
        <article>
          <h2>Workspace settings</h2>
          <button className="active" onClick={toggle}>
            Switch to {dark ? "light" : "dark"} mode
          </button>
          <h3>Data access</h3>
          <p>
            Public builds include aggregate results. With authorised local
            inputs, run .venv/bin/python -m v2.official_view for V1 at the
            repository root and npm run local inside frontend. Use the 127.0.0.1
            address only.
          </p>
        </article>
      )}
      <footer>
        QuantEdge V2 · Historical simulations only &nbsp; / &nbsp; Lightweight
        Charts™ © 2025{" "}
        <a href="https://www.tradingview.com/">TradingView, Inc.</a>
      </footer>
    </main>
  );
}
const root = createRoot(document.getElementById("root")!);
fetch("./research.json")
  .then((x) => x.json())
  .then((r) => root.render(<App r={r} />))
  .catch(() =>
    root.render(<p>Aggregate report unavailable. Restore research.json.</p>),
  );

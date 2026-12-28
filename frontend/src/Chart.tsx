import { useEffect, useRef, useState } from "react";
import {
  createChart,
  CandlestickSeries,
  HistogramSeries,
  LineSeries,
  AreaSeries,
  createSeriesMarkers,
  ColorType,
  CrosshairMode,
  Time,
  LineStyle,
} from "lightweight-charts";
import { Row, Signal, val, date } from "./data";
import { Maximize2, Minimize2 } from "lucide-react";

const up = "#089881",
  down = "#df4759",
  blue = "#316aff",
  amber = "#e7a03b";
function setup(host: HTMLDivElement, dark: boolean) {
  const border = dark ? "#263346" : "#e6ebf1";
  return createChart(host, {
    autoSize: true,
    layout: {
      background: {
        type: ColorType.Solid,
        color: dark ? "#111a27" : "#ffffff",
      },
      textColor: dark ? "#aabace" : "#627488",
      fontSize: 11,
      fontFamily: "Arial",
    },
    grid: {
      vertLines: { visible: false },
      horzLines: { color: dark ? "#202e3c" : "#eff2f6" },
    },
    crosshair: { mode: CrosshairMode.Normal },
    rightPriceScale: { borderColor: border },
    timeScale: { borderColor: border, rightOffset: 3 },
    handleScroll: { vertTouchDrag: false },
  });
}
export function StockChart({
  onSession,
  data,
  trades,
  dark,
}: {
  data: Signal[];
  onSession: (index: number) => void;
  trades: Row[];
  dark: boolean;
}) {
  const host = useRef<HTMLDivElement>(null);
  const [ema, setEma] = useState(true),
    [fills, setFills] = useState(true),
    [wide, setWide] = useState(false);
  const [range, setRange] = useState(120),
    [hover, setHover] = useState<Signal>();
  const current = hover ?? data[data.length - 1];
  useEffect(() => {
    const el = host.current!;
    const c = setup(el, dark);
    const price = c.addSeries(CandlestickSeries, {
      upColor: up,
      downColor: down,
      wickUpColor: up,
      wickDownColor: down,
      borderVisible: false,
    });
    price.setData(
      data.map((r) => ({
        time: r.date,
        open: r.Open,
        high: r.High,
        low: r.Low,
        close: r.Close,
      })),
    );
    price
      .priceScale()
      .applyOptions({ scaleMargins: { top: 0.09, bottom: 0.27 } });
    const vol = c.addSeries(HistogramSeries, {
      priceScaleId: "volume",
      priceFormat: { type: "volume" },
      lastValueVisible: false,
      priceLineVisible: false,
    });
    vol
      .priceScale()
      .applyOptions({ scaleMargins: { top: 0.81, bottom: 0.01 } });
    vol.setData(
      data.map((r) => ({
        time: r.date,
        value: r.Volume,
        color: r.Close >= r.Open ? up + "65" : down + "60",
      })),
    );
    if (ema)
      for (const k of ["fast", "slow"]) {
        c.addSeries(LineSeries, {
          lineWidth: 1,
          color: k === "fast" ? blue : amber,
          priceLineVisible: false,
          lastValueVisible: false,
          crosshairMarkerVisible: false,
        }).setData(data.map((r) => ({ time: r.date, value: r[k] })));
      }
    if (fills) {
      const markers = trades
        .flatMap((t) => [
          {
            time: t.entry as Time,
            position: "belowBar" as const,
            color: up,
            shape: "arrowUp" as const,
            text: "B " + val(t.price),
            size: 0.65,
          },
          {
            time: t.exit as Time,
            position: "aboveBar" as const,
            color: down,
            shape: "arrowDown" as const,
            text: "S " + val(t.fill),
            size: 0.65,
          },
        ])
        .filter((m) => m.time <= data.at(-1)!.date)
        .sort((a, b) => String(a.time).localeCompare(String(b.time)));
      createSeriesMarkers(price, markers);
    }
    setHover(undefined);
    c.subscribeClick((p) => {
      const i = Number(p.logical);
      if (p.logical != null && data[i]) onSession(i);
    });
    c.subscribeCrosshairMove((p) =>
      setHover(p.logical == null ? undefined : data[Number(p.logical)]),
    );
    c.timeScale().setVisibleLogicalRange({
      from: Math.max(-1, data.length - range),
      to: data.length + 3,
    });
    return () => c.remove();
  }, [data, trades, dark, ema, fills, range]);
  useEffect(() => {
    const close = (e: KeyboardEvent) => {
      if (e.key === "Escape") setWide(false);
    };
    window.addEventListener("keydown", close);
    return () => window.removeEventListener("keydown", close);
  }, []);
  return (
    <div className={"chartWrap " + (wide ? "expanded" : "")}>
      <div className="tools">
        <b>1D</b>
        {[
          [21, "1M"],
          [60, "3M"],
          [120, "6M"],
          [252, "1Y"],
          [999, "All"],
        ].map(([n, t]) => (
          <button
            key={n}
            className={range === n ? "active" : ""}
            onClick={() => setRange(+n)}
          >
            {t}
          </button>
        ))}
        <span className="sep" />
        <button className={ema ? "active" : ""} onClick={() => setEma(!ema)}>
          EMA
        </button>
        <button
          className={fills ? "active" : ""}
          onClick={() => setFills(!fills)}
        >
          Fills
        </button>
        <button
          className="push"
          aria-label="Expand chart"
          onClick={() => setWide(!wide)}
        >
          {wide ? <Minimize2 /> : <Maximize2 />}
        </button>
      </div>
      <div className="ohlc">
        <span>{date(current.date)}</span>
        {["Open", "High", "Low", "Close"].map((k) => (
          <span key={k}>
            {k[0]} <b>{val(current[k])}</b>
          </span>
        ))}
        <span>
          Vol <b>{val(current.Volume / 1e6)}M</b>
        </span>
      </div>
      {ema && (
        <div className="ohlc">
          <span className="blue">EMA 20 &nbsp;{val(current.fast)}</span>
          <span style={{ color: amber }}>EMA 50 &nbsp;{val(current.slow)}</span>
        </div>
      )}
      <div className="canvas" ref={host} />
    </div>
  );
}
export function PortfolioChart({
  rows,
  dark,
  draw = false,
}: {
  rows: Row[];
  dark: boolean;
  draw?: boolean;
}) {
  const ref = useRef<HTMLDivElement>(null);
  const [current, setCurrent] = useState<Row>();
  useEffect(() => {
    const c = setup(ref.current!, dark);
    setCurrent(undefined);
    if (draw)
      c.addSeries(AreaSeries, {
        lineColor: down,
        topColor: down + "14",
        bottomColor: down + "14",
        priceLineVisible: false,
        priceFormat: { type: "percent" },
      }).setData(rows.map((x) => ({ time: x.date, value: 100 * x.drawdown })));
    else
      for (const [k, color] of [
        ["equity", blue],
        ["benchmark", "#8592ac"],
        ["equal_weight", amber],
      ]) {
        c.addSeries(LineSeries, {
          lineWidth: 2,
          lineStyle: LineStyle.Solid,
          color,
          priceLineVisible: false,
          lastValueVisible: false,
        }).setData(rows.map((x) => ({ time: x.date, value: x[k] })));
      }
    c.timeScale().fitContent();
    c.subscribeCrosshairMove((e) =>
      setCurrent(e.logical == null ? undefined : rows[Number(e.logical)]),
    );
    return () => c.remove();
  }, [rows, dark, draw]);
  const row = current ?? rows.at(-1)!;
  return (
    <>
      <div className="ohlc">
        {date(row.date)}
        {draw ? (
          <span className="neg">{val(row.drawdown * 100)}%</span>
        ) : (
          <>
            <span className="blue">Portfolio {val(row.equity)}</span>
            <span>Nifty {val(row.benchmark)}</span>
            <span style={{ color: amber }}>Basket {val(row.equal_weight)}</span>
          </>
        )}
      </div>
      <div style={{ height: draw ? 155 : 320 }} ref={ref} />
    </>
  );
}

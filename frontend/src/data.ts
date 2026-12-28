export type Row = Record<string, any>;
export type Signal = Row & {
  symbol: string;
  date: string;
  action: string;
  score: number;
  reason: string;
  qty: number;
  Close: number;
  change: number;
};
export type PrivateData = {
  curve: Row[];
  trades: Row[];
  series: Record<string, Signal[]>;
};
export type Report = {
  portfolio: Record<string, Row[]>;
  lock: { overall: string; families: Record<string, string> };
  config: Row;
  rules: Record<string, Row>;
  factors: string[];
  annual: Row[];
  experiments: Row[];
  monthly: Row[];
  diagnostics: Row[];
  neighbors: Row[];
  contributions: Row[];
  walk_forward: Row[];
};
export const names: Record<string, string> = {
  "TCS.NS": "Tata Consultancy Services",
  "RELIANCE.NS": "Reliance Industries",
  "LT.NS": "Larsen & Toubro",
  "TITAN.NS": "Titan Company",
  "SUNPHARMA.NS": "Sun Pharmaceutical",
};
export const family: Record<string, string> = {
  A: "Adaptive",
  B: "Rotation",
  C: "Trend following",
  D: "Hybrid",
  V: "QuantEdge V1",
};
export const periods: Record<string, string> = {
  development: "2022–24 · Development",
  validation: "2025 · Retrospective",
  retrospective: "2026 · Retrospective",
};
export const label: Record<string, string> = {
  momentum: "Momentum",
  trend: "Trend",
  volume: "Volume",
  volatility: "Volatility",
  resilience: "Resilience",
};
export const short = (s: string) => s.replace(".NS", "");
export const val = (x: number, n = 2) =>
  x == null
    ? "—"
    : x.toLocaleString("en-IN", {
        minimumFractionDigits: n,
        maximumFractionDigits: n,
      });
export const pct = (x: number) =>
  x == null ? "—" : (x > 0 ? "+" : "") + val(x * 100) + "%";
export const money = (x: number) => (x == null ? "—" : "₹" + val(x));
export const tone = (x: number) => (x > 0 ? "pos" : x < 0 ? "neg" : "");
export const actionColor = (a: string) =>
  a === "BUY" ? "pos" : a === "SELL" ? "neg" : a === "HOLD" ? "blue" : "muted";
export const date = (s: string) =>
  new Date(s + "T00:00:00").toLocaleDateString("en-GB", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  });

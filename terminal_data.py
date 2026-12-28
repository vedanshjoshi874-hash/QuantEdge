"""Presentation helpers for saved QuantEdge records. No strategy execution."""
import json
from pathlib import Path
import hashlib
import math
import os

import pandas as pd
import streamlit as st
import engine

ROOT = Path(__file__).resolve().parent
CFG = engine.STRATEGY
NAMES = dict(trend="Trend", momentum="Momentum", volume="Volume", volatility="Volatility",
             resilience="Relative Market Resilience")
WINDOWS = {"test":"2026 · Official holdout", "validation":"2025 · Diagnostic validation",
           "development":"2022–24 · Development"}
PORTS = {"equity":"QuantEdge", "benchmark":"Nifty 50", "equal_weight":"Equal weight"}
FROZEN = "776436080858833d71a7bff970df6572e711aedd"


def folder(period):
    if period == "test":
        return ROOT/"results/holdout"
    return ROOT/"results/research/volume"/period


def stamp(path):
    try:
        info = path.stat()
        return info.st_mtime_ns, info.st_size
    except OSError:
        return None


@st.cache_data(show_spinner=False, max_entries=80)
def _read(path, version, checksum):
    if not version or (checksum and hashlib.sha256(path.read_bytes()).hexdigest()!=checksum):
        return pd.DataFrame()
    return pd.read_csv(path)


def table(path, columns, dates=(), checksum=None):
    try:
        frame = _read(path, stamp(path), checksum)
        if frame.empty or not set(columns).issubset(frame):
            return pd.DataFrame()
        for col in dates:
            frame[col] = pd.to_datetime(frame[col], errors="raise")
        return frame.dropna(subset=list(dates)) if dates else frame
    except (OSError, ValueError, KeyError, pd.errors.ParserError):
        return pd.DataFrame()


def metadata():
    try:
        record = json.loads((folder("test")/"complete.json").read_text())
        if (record["commit"] == FROZEN and record["cutoff"] == CFG["test"][1]
                and record["start"] == CFG["test"][0] and record["completed_utc"]
                and record["config_sha256"] == hashlib.sha256((ROOT/"config.json").read_bytes()).hexdigest()
                and set(record["outputs"]) == {"metrics.json","equity.csv","trades.csv","signals.csv"}):
            return record
    except (OSError, ValueError, TypeError, KeyError):
        pass
    return {}


def metrics(period):
    try:
        raw = (folder(period)/"metrics.json").read_bytes()
        if period=="test" and hashlib.sha256(raw).hexdigest()!=metadata()["outputs"]["metrics.json"]:
            return {}
        m = json.loads(raw)
        required = {"weights","buy","sell","cost_per_side","monthly_returns","net_return",
                    "max_drawdown","avg_invested","avg_cash","target_months","months","trade_count",*(k+"_return" for k in ["benchmark","equal_weight"])}
        if required.issubset(m) and m["period"]==period and m["weights"]==CFG["weights"]:
            return m
    except (OSError, ValueError, TypeError, KeyError):
        pass
    return {}


def public_only():
    return os.getenv("QUANTEDGE_PUBLIC","").lower() in {"1","true","yes"}


def private(period, name):
    if public_only():
        return pd.DataFrame()
    fields = {"signals": ["date","symbol","score","decision",*NAMES],
              "equity": ["date","drawdown","cash","positions","monthly_halt","risk_halt",*PORTS],
              "trades": ["symbol","entry_date","exit_date","quantity","pnl","reason",
                         "entry_reason","entry_price","exit_price"]}
    file = name+".csv"
    checksum = metadata().get("outputs",{}).get(file,"missing") if period=="test" else None
    dates = ["entry_date","exit_date"] if name=="trades" else ["date"]
    return table(folder(period)/file, fields[name], dates, checksum)


def monthly(period):
    frame = table(folder(period)/"monthly.csv", ["date",*PORTS], ["date"])
    if frame.empty:
        return frame
    # Reject incomplete series before compounding monthly benchmark returns.
    expected = pd.period_range(*CFG[period], freq="M")
    if not pd.PeriodIndex(frame.date, freq="M").equals(expected) or frame[list(PORTS)].isna().any().any():
        return pd.DataFrame()
    return frame


def levels(period):
    daily = private(period,"equity")
    if not daily.empty:
        return daily.set_index("date"), True
    months = monthly(period)
    if months.empty:
        return months, False
    values = (1 + months.set_index("date")[list(PORTS)]).cumprod()*CFG["initial_capital"]
    values.index = (values.index+pd.offsets.MonthEnd(0)).where(
        values.index+pd.offsets.MonthEnd(0)<=pd.Timestamp(CFG[period][1]), pd.Timestamp(CFG[period][1]))
    values.loc[pd.Timestamp(CFG[period][0])] = CFG["initial_capital"]
    values = values.sort_index()
    values["drawdown"] = values.equity/values.equity.cummax()-1
    return values, False


def candles(period, symbol, end):
    base = ROOT/"data"/("holdout" if period=="test" else "raw")
    if public_only() or symbol not in CFG["symbols"]:
        return pd.DataFrame()
    checksum = None
    if period=="test":
        checksum = metadata().get("snapshot",{}).get("hashes",{}).get(symbol,"missing")
    f = table(base/(symbol+".csv"),["Date","Open","High","Low","Close","Volume"],["Date"],checksum)
    if f.empty:
        return f
    f = f.set_index("Date").sort_index().loc[:min(pd.Timestamp(end),pd.Timestamp(CFG[period][1]))].copy()
    for n in (20,50):
        f[f"EMA {n}"] = f.Close.ewm(span=n,adjust=False,min_periods=n).mean()
    return f


def diagnose(name):
    key = "experiment" if name=="ablation" else "bps"
    columns = {}
    for p in reversed(WINDOWS):
        root = ROOT/"results/post_holdout_diagnostics" if p=="test" else folder(p)
        f = table(root/(name+".csv"),[key,"net_return"])
        if not f.empty:
            columns[p] = f.set_index(key).net_return
    return pd.DataFrame(columns)


def explain(row, m):
    action = row.decision
    if pd.isna(row.score):
        return "Incomplete score. No new entry is eligible."
    if action=="SELL":
        cause = row.get("exit_reason")
        if pd.notna(cause) and cause != "score exit":
            return f"Exit the existing position under the {cause}."
        return f"Exit the existing long. Score {row.score:+.1f} reached the {m['sell']:g} exit threshold."
    if action=="HOLD":
        return f"Retain the existing long above {m['sell']:g}, subject to the trailing stop."
    if action=="BUY":
        text = f"New long candidate at or above {m['buy']:g}."
    elif row.score>=m["buy"]:
        return "The score meets the entry threshold, but portfolio controls blocked entry."
    else:
        text = f"No position. Score below {m['buy']:g}."
    weights = {NAMES[k]:row[k]*v for k,v in m["weights"].items()}
    key = max(weights, key=lambda k:abs(weights[k]))
    return f"{text} Largest contribution from {key.lower()} ({weights[key]:+.1f})."


def size(equity, cash, price, atr, fee):
    distance = 2*atr
    if min(price,atr,equity)<=0 or cash<0 or distance>=price:
        return None
    risk = distance + fee*(2*price-distance)
    unit = price*(1+fee)
    limits = {"Planned risk":equity*engine.RISK/risk, "Allocation cap":equity*engine.CAP/unit,
              "Available cash":cash/unit}
    qty = math.floor(min(limits.values()))
    return qty, price-distance, qty*unit, qty*risk, min(limits,key=limits.get)

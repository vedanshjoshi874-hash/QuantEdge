"""Download daily historical data; no strategy evaluation or holdout returns."""
import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
REQUIRED = ["Open", "High", "Low", "Close", "Volume"]

def validate(frame):
    if frame.empty: raise ValueError("Empty price history")
    if not set(REQUIRED).issubset(frame.columns): raise ValueError("Missing OHLCV columns")
    if frame.index.has_duplicates or not frame.index.is_monotonic_increasing:
        raise ValueError("Duplicate or unsorted dates")
    x = frame[REQUIRED]
    if x.isna().any().any(): raise ValueError("Missing OHLCV values")
    if (x[["Open","High","Low","Close"]] <= 0).any().any() or (x.Volume < 0).any():
        raise ValueError("Invalid prices or volume")
    if ((x.High < x[["Open","Low","Close"]].max(axis=1)) | (x.Low > x[["Open","High","Close"]].min(axis=1))).any():
        raise ValueError("Inconsistent OHLC bounds")

def main():
    import yfinance as yf
    cfg = json.loads((ROOT / "config.json").read_text())
    out = ROOT / "data/raw"
    out.mkdir(parents=True, exist_ok=True)
    failures = []
    for symbol in cfg["symbols"] + [cfg["benchmark"]]:
        try:
            frame = yf.Ticker(symbol).history(start=cfg["download_start"], end=cfg["download_end_exclusive"], interval="1d", auto_adjust=False, actions=True, raise_errors=True)
            frame.index = pd.DatetimeIndex(frame.index).tz_localize(None).normalize()
            frame.index.name = "Date"
            frame = frame.sort_index()
            validate(frame)
            first, last = frame.index.min(), frame.index.max()
            if first > pd.Timestamp(cfg["download_start"]) + pd.Timedelta(days=14) or last < pd.Timestamp(cfg["download_end_exclusive"]) - pd.Timedelta(days=10):
                raise ValueError(f"Unexpected date coverage: {first.date()} to {last.date()}")
            path = out / (symbol.replace("^", "") + ".csv")
            frame.to_csv(path)
            print(f"OK {symbol}: {len(frame)} rows, {first.date()} to {last.date()}")
        except Exception as exc:
            failures.append(symbol)
            print(f"FAILED {symbol}: {exc}")
    if failures: raise SystemExit("Download incomplete: " + ", ".join(failures))
    print("Data downloaded. Holdout performance has not been evaluated.")

if __name__ == "__main__": main()

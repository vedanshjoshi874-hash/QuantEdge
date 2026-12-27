"""Isolated one-shot evaluation. Never invoked by the research runner."""
import argparse
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import platform
import subprocess
from datetime import date, datetime, timezone, timedelta

import pandas as pd
import numpy as np
import engine
from download_data import validate, REQUIRED

ROOT = Path(__file__).resolve().parent
SNAPSHOT = ROOT/'data/holdout'
RESULT = ROOT/'results/holdout'
MANIFEST = ROOT/'results/research/manifest.sha256'
FILES = ['engine.py','download_data.py','holdout.py','run_backtest.py','optimize.py',
         'dashboard.py','config.json','requirements.txt','results/research/candidate.json']
HOLIDAY = '2026-01-15'  # NSE/CMTR/72260
FIELDS = REQUIRED + ['Dividends','Stock Splits']


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path, obj):
    with path.open('x') as f:
        json.dump(obj, f, indent=2, allow_nan=False)


def git(*args):
    return subprocess.check_output(['git',*args], cwd=ROOT, text=True).strip()


def verify_freeze(commit):
    if git('status','--porcelain','--untracked-files=all') or git('rev-parse','HEAD') != commit:
        raise ValueError('Require clean tree at the approved full commit hash')
    git('ls-files','--error-unmatch',*FILES,str(MANIFEST.relative_to(ROOT)))
    expected = ''.join(f'{digest(ROOT/name)}  {name}\n' for name in FILES)
    if MANIFEST.read_text() != expected:
        raise ValueError('Frozen checksums differ')
    cfg = engine.STRATEGY
    spec = json.loads((ROOT/FILES[-1]).read_text())
    if spec != {k:cfg[k] for k in ['buy','sell','cost','weights']}:
        raise ValueError('Candidate and configuration disagree')
    pins = dict(line.split('==') for line in (ROOT/'requirements.txt').read_text().splitlines())
    if any(version(k) != v for k,v in pins.items()):
        raise ValueError('Dependency version mismatch')
    return dict(commit=commit, config_sha256=digest(ROOT/'config.json'),
                manifest_sha256=digest(MANIFEST), python=platform.python_version(), dependencies=pins)


def normalize(frame, start, cutoff):
    f = frame.copy()
    f.index = pd.DatetimeIndex(f.index).tz_localize(None).normalize()
    f.index.name = 'Date'
    if f.empty or f.index.min() < pd.Timestamp(start) or f.index.max() > pd.Timestamp(cutoff):
        raise ValueError('Snapshot outside cutoff')
    # Apply to every symbol before alignment. Never edit the source CSV.
    f = f.drop(index=pd.Timestamp(HOLIDAY), errors='ignore')
    validate(f)
    if not np.isfinite(f[FIELDS].to_numpy()).all():
        raise ValueError('Non-finite price or action')
    return f[FIELDS]


def fetch(symbol, start, end):
    import yfinance as yf
    return yf.Ticker(symbol).history(start=start, end=end, interval='1d',
                                    auto_adjust=False, actions=True, raise_errors=True)


def filename(symbol):
    return symbol.replace('^','')+'.csv'


def check_history(data, cfg, last):
    legacy = engine.load_prices(cfg, cfg['validation'][1])
    dates = data[cfg['benchmark']].index
    if dates[-1].date().isoformat() != last:
        raise ValueError('Missing expected last session')
    for symbol, f in data.items():
        if not f.index.equals(dates):
            raise ValueError('Snapshot date mismatch')
        old = legacy[symbol][FIELDS]
        if old.index[0] > pd.Timestamp(cfg['download_start']) + pd.Timedelta(days=14):
            raise ValueError('Incomplete warm-up')
        try:
            pd.testing.assert_frame_equal(
                old,
                f.loc[:cfg['validation'][1], FIELDS],
                check_dtype=False,
                check_freq=False,
                check_index_type=False,
                rtol=1e-10,
                atol=1e-10
            )
        except AssertionError:
            raise ValueError(f'{symbol} historical revision. Reconcile before evaluation.') from None


def snapshot(cfg, cutoff, last, provider=fetch, *, commit=None):
    if SNAPSHOT.exists():
        raise FileExistsError('Snapshot already exists')
    end = (date.fromisoformat(cutoff)+timedelta(days=1)).isoformat()
    data = {}
    removed = []
    for symbol in cfg['symbols']+[cfg['benchmark']]:
        raw = provider(symbol, cfg['download_start'], end)
        data[symbol] = normalize(raw,cfg['download_start'],cutoff)
        if len(raw) != len(data[symbol]):
            removed.append(symbol)
    check_history(data,cfg,last)
    SNAPSHOT.mkdir(parents=True,exist_ok=False)
    for symbol, frame in data.items():
        frame.to_csv(SNAPSHOT/filename(symbol),mode='x')
    write_json(SNAPSHOT/'snapshot.json',dict(commit=commit,cutoff=cutoff,last=last,holiday_removed=removed,
        hashes={s:digest(SNAPSHOT/filename(s)) for s in data}))


def reconcile(cfg, cutoff, last, provenance):
    if RESULT.exists():
        raise FileExistsError('Holdout already reserved or completed')
    meta = json.loads((SNAPSHOT/'snapshot.json').read_text())
    if provenance.get('commit') != meta['commit']:
        raise ValueError('Snapshot belongs to another frozen revision')
    if (meta['cutoff'],meta['last']) != (cutoff,last):
        raise ValueError('Snapshot window changed')
    data = {}
    for symbol in cfg['symbols']+[cfg['benchmark']]:
        path = SNAPSHOT/filename(symbol)
        if digest(path) != meta['hashes'][symbol]:
            raise ValueError('Snapshot hash mismatch')
        frame = pd.read_csv(path,index_col='Date',parse_dates=True)
        data[symbol] = normalize(frame,cfg['download_start'],cutoff)
    check_history(data,cfg,last)
    start = cfg['test'][0]
    dates = data[cfg['benchmark']].loc[start:cutoff].index
    if len(dates)<2 or dates[0]>pd.Timestamp(start)+pd.Timedelta(days=7):
        raise ValueError('Incomplete evaluation period')
    return data, meta, dates


def evaluate(cfg, cutoff, last, provenance):
    data, meta, dates = reconcile(cfg, cutoff, last, provenance)
    start = cfg['test'][0]
    # Atomic reservation before simulation. Failure leaves an unmistakable incomplete run.
    RESULT.mkdir(parents=True,exist_ok=False)
    eq,tr,sig = engine.simulate(data,engine.prepare(data,cfg),cfg,start,cutoff)
    report = engine.metrics(eq,tr,cfg['initial_capital'])
    report.update(period='test',weights=cfg['weights'],buy=cfg['buy'],sell=cfg['sell'],
                  cost_per_side=cfg['cost'])
    eq.to_csv(RESULT/'equity.csv')
    tr.to_csv(RESULT/'trades.csv',index=False)
    sig.to_csv(RESULT/'signals.csv',index=False)
    write_json(RESULT/'metrics.pending',report)
    outputs = {name:digest(RESULT/name) for name in ('equity.csv','trades.csv','signals.csv')}
    outputs['metrics.json'] = digest(RESULT/'metrics.pending')
    provenance.update(snapshot=meta, start=start, cutoff=cutoff, sessions=len(eq),
                      first_session=str(dates[0].date()),last_session=last,
                      completed_utc=datetime.now(timezone.utc).isoformat(),
                      outputs=outputs)
    write_json(RESULT/'pending.json',provenance)
    (RESULT/'metrics.pending').rename(RESULT/'metrics.json')
    (RESULT/'pending.json').rename(RESULT/'complete.json')


def completed(directory):
    try:
        record=json.loads((directory/'complete.json').read_text())
        hashes=record['outputs']
        return (record['cutoff']==engine.STRATEGY['test'][1]
                and record['start']==engine.STRATEGY['test'][0]
                and record['commit']==record['snapshot']['commit']
                and record['sessions']>=2 and record['completed_utc']
                and record['config_sha256']==digest(ROOT/'config.json')
                and set(hashes)=={'metrics.json','equity.csv','signals.csv','trades.csv'}
                and all(digest(directory/k)==v for k,v in hashes.items() if k=='metrics.json' or (directory/k).exists()))
    except (OSError,ValueError,KeyError,TypeError,AttributeError):
        return False


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('action',choices=['download','reconcile','evaluate'])
    parser.add_argument('--frozen-commit',required=True)
    parser.add_argument('--cutoff',required=True)
    parser.add_argument('--last-session',required=True)
    parser.add_argument('--approved',required=True,action='store_true')
    args=parser.parse_args()
    cfg=engine.STRATEGY
    start,end=cfg['test']
    if RESULT.exists():
        parser.error('Already reserved or completed. Do not repeat the evaluation.')
    if not (start <= args.last_session == cfg['expected_last_session'] <= args.cutoff == end
            and (date.fromisoformat(end)+timedelta(days=1)).isoformat() == cfg['download_end_exclusive']):
        parser.error('Require frozen cutoff, expected last session and exclusive download end')
    provenance=verify_freeze(args.frozen_commit)
    if args.action=='download':
        snapshot(cfg,end,args.last_session,commit=args.frozen_commit)
    elif args.action=='reconcile':
        reconcile(cfg,end,args.last_session,provenance)
    else:
        evaluate(cfg,end,args.last_session,provenance)
    print(args.action,'completed')


if __name__=='__main__':
    main()

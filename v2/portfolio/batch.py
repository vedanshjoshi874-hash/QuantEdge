"""Portfolio-only batch. No invocation of earlier experiments or official evaluation."""
from itertools import product
from pathlib import Path
import json
import math
import subprocess

import pandas as pd
import engine
from v2.model import CFG, OUT, ROOT, SYMS, inputs, weights, size
from v2.research import PERIODS, digest, load, references

HERE = Path(__file__).resolve().parent
RESULT = HERE / 'results'
COST = CFG['cost']
START = CFG['initial_capital']
WEIGHTS = weights('static', 'sideways')


def grid():
    rules = [(c, n, f, 'base') for c, n, f in product([0, .4, .6, .8], [2, 3], 'FM')]
    rules += [(.6, 3, f, mode) for mode, f in product(['regime', 'inverse', 'both'], 'FM')]
    return [dict(id=f'P{i:02}', core=c, count=n, schedule=f, mode=m)
            for i, (c, n, f, m) in enumerate(rules, 1)]


def target(day, rule):
    scores = {s: sum(w * day[s][k] for k, w in WEIGHTS.items()) for s in SYMS}
    if not all(math.isfinite(x) for x in scores.values()):
        raise ValueError('Invalid score after warm-up')
    eligible = sorted((s for s in SYMS if scores[s] > 0), key=lambda s: (-scores[s], s))
    scale = 1.
    if rule['mode'] in ('regime', 'both'):
        scale = {'bull': 1., 'sideways': .75, 'bear': .4}[day[SYMS[0]]['regime']]
    amounts = dict.fromkeys(SYMS, 0.)
    for group, share in [(SYMS, rule['core']), (eligible[:rule['count']], 1-rule['core'])]:
        units = {s: day[s]['Close']/day[s]['atr'] if rule['mode'] in ('inverse', 'both')
                 else 1. for s in group}
        for s, u in units.items():
            amounts[s] += scale * share * u / sum(units.values())
    return {s: (min(w, engine.CAP), day[s]['atr']) for s, w in amounts.items()}


def simulate(frames, dates, rule):
    cash = peak = base = float(START)
    blocked = halt = False
    qty = dict.fromkeys(SYMS, 0)
    stop = dict.fromkeys(SYMS, 0.)
    pending = {}
    rows = []
    for i, date in enumerate(dates):
        first = not i or date.month != dates[i-1].month
        if first:
            base = rows[-1]['equity'] if i else START
            blocked = False
        day = {s: frames[s][date] for s in SYMS}
        gross = 0.
        final = i == len(dates)-1

        def equity(field):
            return cash + sum(qty[s]*day[s][field] for s in SYMS)

        def trade(s, count, price):
            nonlocal cash, gross
            value = count*price
            cash -= value + abs(value)*COST
            gross += abs(value)
            qty[s] += count
            if not qty[s]:
                stop[s] = 0.

        def check(value):
            nonlocal blocked, halt
            blocked |= value <= base*(1-engine.MONTH_LIMIT)
            halt |= value <= peak*(1-engine.DD_LIMIT)
            return blocked or halt

        gaps = set()
        for s, bar in day.items():
            cash += qty[s]*bar['Dividends']
            if qty[s] and bar['Open'] <= stop[s]:
                trade(s, -qty[s], bar['Open'])
                gaps.add(s)
        nav = equity('Open')
        if check(nav):
            for s in SYMS:
                trade(s, -qty[s], day[s]['Open'])
        elif pending and not final:
            desired = {}
            for s, (weight, atr) in pending.items():
                price = day[s]['Open']
                max_qty, _ = size(nav, nav, price, atr, COST)
                desired[s] = min(max_qty, int(nav*weight/(price*(1+COST))))
                if desired[s] < qty[s]:
                    trade(s, desired[s]-qty[s], price)
            for s in SYMS:
                if s not in gaps and desired[s] > qty[s]:
                    price = day[s]['Open']
                    count = min(desired[s]-qty[s], int(cash/(price*(1+COST))))
                    if count:
                        trade(s, count, price)
                        stop[s] = max(stop[s], price-2*pending[s][1])
        for s, bar in day.items():
            if qty[s] and bar['Low'] <= stop[s]:
                trade(s, -qty[s], stop[s])
            elif final:
                trade(s, -qty[s], bar['Close'])
            elif qty[s]:
                stop[s] = max(stop[s], bar['Close']-2*bar['atr'])
        nav = equity('Close')
        peak = max(peak, nav)
        check(nav)
        assert cash >= -1e-7 and min(qty.values()) >= 0 and math.isfinite(nav)
        rows.append(dict(equity=nav, cash=cash, gross=gross, halted=halt, paused=blocked))
        review = first if rule['schedule']=='M' else i % 10 == 0
        pending = target(day, rule) if review and not final and not (blocked or halt) else {}
    return pd.DataFrame(rows, index=dates)


def baselines(period, data, ref):
    folder = Path('results/holdout' if period=='retrospective' else 'results/research/volume/'+period)
    v1 = pd.read_csv(folder/'equity.csv', index_col='date', parse_dates=True)
    fills = pd.read_csv(folder/'trades.csv')
    b = json.loads((ROOT/'private'/f'{period}-B07.json').read_text())
    b07 = pd.DataFrame(b['curve']).set_index('date')
    b07.index = pd.to_datetime(b07.index)
    for frame in (v1, b07):
        assert frame.index.equals(ref.index)
        assert (frame[ref.columns]-ref).abs().max().max() < 1e-5
    gross1 = (fills.quantity*(fills.entry_price+fills.exit_price)).sum()
    gross2 = sum(t['qty']*(t['price']+t['fill']) for t in b['trades'])
    basket = ref.equal_weight
    value = pd.Series(0., index=ref.index)
    traded = 0.
    for s in SYMS:
        prices = data[s].Close.loc[ref.index]
        q = int(START/len(SYMS)/(prices.iloc[0]*(1+COST)))
        value += q*prices
        traded += q*(prices.iloc[0]+prices.iloc[-1])
    value.iloc[-1] = 0
    return [('V1', v1.equity, v1.cash, gross1), ('B07', b07.equity, b07.cash, gross2),
            ('Nifty', ref.benchmark, ref.benchmark*0, None),
            ('Basket', basket, basket-value, traded)]


def measure(name, equity, cash, traded):
    daily = equity.pct_change()
    daily.iloc[0] = equity.iloc[0]/START-1
    years = equity.groupby(equity.index.year).last()
    annual = years/years.shift(fill_value=START)-1
    dd = equity/equity.cummax().clip(lower=START)-1
    return dict(id=name, net=equity.iloc[-1]/START-1, dd=dd.min(), trough=str(dd.idxmin().date()),
                sharpe=engine.sharpe_ratio(daily), invested=(1-cash/equity).mean(),
                turnover=None if traded is None else traded/equity.mean(),
                fees=0 if traded is None else traded*COST, **{str(k): v for k,v in annual.items()})


def select(frame):
    p = frame.iloc[4:].copy()
    years = ['2022','2023','2024']
    excess = p[years] - frame.loc['Nifty',years].astype(float)
    basket = p[years] - frame.loc['Basket',years].astype(float)
    p['score'] = (100*excess.median(axis=1)+50*excess.min(axis=1)+50*basket.median(axis=1)
                  +4*p.sharpe+100*p.dd-.1*p.turnover)
    p['eligible'] = (p.net>0) & (p.dd>=-.10) & p.sharpe.map(math.isfinite)
    good = p[p.eligible].sort_values('score', ascending=False, kind='stable')
    return p, good.index[0] if len(good) else None


def run():
    if subprocess.check_output(['git','branch','--show-current'], text=True).strip()!='research/v2':
        raise RuntimeError('Wrong branch')
    subprocess.run(['sha256sum','-c',str(HERE/'protocol.sha256')],check=True)
    original = json.loads((OUT/'lock.json').read_text())
    assert all(digest(ROOT/k)==v for k,v in original['source'].items())
    RESULT.mkdir(exist_ok=False)
    pd.DataFrame(grid()).to_csv(RESULT/'grid.csv', index=False)
    for period in PERIODS:
        data = load(period)
        ref = references(data,*CFG[period])
        features = inputs(data)
        rows = [measure(*args) for args in baselines(period, data, ref)]
        for rule in grid():
            eq = simulate(features,ref.index,rule)
            rows.append(dict(**measure(rule['id'],eq.equity,eq.cash,eq.gross.sum()),
                             halt_days=eq.halted.sum(), monthly_flag_days=eq.paused.sum()))
        frame = pd.DataFrame(rows).set_index('id')
        for k in ['V1','B07','Nifty','Basket']:
            frame['vs_'+k] = frame.net-frame.at[k,'net']
        frame.to_csv(RESULT/(period+'.csv'))
        if period=='development':
            rank, chosen = select(frame)
            rank.to_csv(RESULT/'ranking.csv')
            lock = dict(selected=chosen, protocol=digest(Path('V2_PORTFOLIO_PROTOCOL.md')),
                        source=digest(Path(__file__)), development=digest(RESULT/'development.csv'))
            (RESULT/'lock.json').write_text(json.dumps(lock,indent=2))
            print(lock,flush=True)
        print(period, 'complete',flush=True)


if __name__=='__main__':
    run()

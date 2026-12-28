"""Read-only local V1 presentation adapter. Never run a trading simulation."""
import json
import numpy as np
import pandas as pd
from .model import CFG, ROOT, SYMS, inputs, size
from .research import PERIODS, load
from .export import records, save


def build(period):
    source = ROOT.parent / ('results/holdout' if period == 'retrospective'
                            else 'results/research/volume/'+period)
    cfg = json.loads((ROOT.parent/'results/research/candidate.json').read_text())
    prices = load(period)
    features = inputs(prices)
    curve = pd.read_csv(source/'equity.csv', index_col='date', parse_dates=True)
    dates = curve.index
    signals = pd.read_csv(source/'signals.csv', parse_dates=['date']).fillna({'exit_reason': ''})
    trades = pd.read_csv(source/'trades.csv').rename(columns={
        'entry_date':'entry','exit_date':'exit','quantity':'qty','entry_price':'price',
        'exit_price':'fill','reason':'why','entry_reason':'basis'})
    trades['sessions'] = [len(curve.loc[a:b]) for a,b in zip(trades.entry,trades.exit)]
    series = {}
    for symbol in SYMS:
        log = signals[signals.symbol == symbol].set_index('date')
        assert log.index.equals(dates)
        change = prices[symbol].Close.pct_change()
        held = {}
        for t in trades[trades.symbol == symbol].itertuples():
            first = dates.get_loc(pd.Timestamp(t.entry))
            assert first > 0
            stop = t.price - 2*features[symbol][dates[first-1]]['atr']
            for day in dates[first:dates.get_loc(pd.Timestamp(t.exit))]:
                x = features[symbol][day]
                stop = max(stop, x['Close']-2*x['atr'])
                held[day] = (t.qty, stop)
        rows = []
        for day, signal in log.iterrows():
            x = features[symbol][day]
            qty, stop = held.get(day, (0,None))
            action = signal.decision
            assert bool(qty) == (action in ('SELL','HOLD'))
            assert np.isclose(signal.score, sum(x[k]*w for k,w in cfg['weights'].items()),atol=1e-8,rtol=0)
            nav = curve.loc[day]
            plan, risk = size(nav.equity, nav.cash, x['Close'], x['atr'], cfg['cost'])
            reason = signal.exit_reason or {
                'BUY': f"Score {signal.score:+.2f} ≥ {cfg['buy']} · entry signal",
                'HOLD': 'Long position · above exit threshold',
                'STAY OUT': 'Risk halt' if nav.risk_halt or nav.monthly_halt else 'Below entry threshold'
            }[action]
            if day == dates[-1]:
                reason = 'Final close · signal only, no further orders'
            rows.append(dict(**x, date=str(day.date()), symbol=symbol, change=change.at[day],
                             qty=qty, stop=stop, action=action, reason=reason, score=signal.score,
                             weights=cfg['weights'], plan=plan if action=='BUY' else 0,
                             risk=plan*risk if action=='BUY' else None))
        series[symbol] = records(pd.DataFrame(rows))
    curve.index = dates.strftime('%Y-%m-%d')
    return dict(curve=records(curve.reset_index()), series=series, trades=records(trades))


if __name__ == '__main__':
    directory = ROOT/'private'
    directory.mkdir(exist_ok=True)
    for period in PERIODS:
        history = build(period)
        save(directory/f'{period}-V1.json', history)
        print(period, len(history['curve']), len(history['trades']))

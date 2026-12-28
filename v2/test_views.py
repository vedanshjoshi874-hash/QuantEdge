"""Reconcile saved research and local presentation inputs without simulating trades."""
import json
import numpy as np
import pandas as pd
import pytest
from .model import ROOT, OUT, CFG, SYMS
from .research import PERIODS, load
from .export import records

REPORT = json.loads((ROOT.parent/'frontend/public/research.json').read_text())


def test_public_sources():
    for name in ['annual','monthly','experiments','diagnostics','contributions','neighbors','walk_forward','exits']:
        assert REPORT[name] == records(pd.read_csv(OUT/f'{name}.csv'))
    for name in ['grid', *PERIODS]:
        assert REPORT['portfolio'][name] == records(pd.read_csv(ROOT/f'portfolio/results/{name}.csv'))
    for period in PERIODS:
        group = REPORT['portfolio'][period]
        assert len({x['id'] for x in group}) == 26
        for row in group:
            for k in ('V1','B07','Nifty','Basket'):
                assert row['vs_'+k] == pytest.approx(row['net']-next(x['net'] for x in group if x['id']==k),abs=2e-10)
    core = {x['id'] for x in REPORT['portfolio']['grid'] if x['core']>0}
    assert len(core)==18
    assert sum(x['id'] in core and x['halt_days']>0 and x['2023']==x['2024']==0
               and x['trough'].startswith('2022') for x in REPORT['portfolio']['development'])==17


@pytest.mark.parametrize('period',PERIODS)
def test_chart_sources(period):
    import engine
    path = ROOT/'private'
    ids = ['V1', *REPORT['lock']['families'].values()]
    if not all((path/f'{period}-{k}.json').exists() for k in ids):
        pytest.skip('Requires authorized local histories')
    raw = load(period)
    source = ROOT.parent/('results/holdout' if period=='retrospective' else 'results/research/volume/'+period)
    actual = pd.read_csv(source/'equity.csv',index_col='date')
    dates = pd.to_datetime(actual.index)
    for key in ids:
        data = json.loads((path/f'{period}-{key}.json').read_text())
        eq = pd.DataFrame(data['curve']).set_index('date')
        assert eq.index.equals(actual.index)
        assert eq.index.is_unique and eq.index.is_monotonic_increasing
        cols = ['benchmark','equal_weight'] if key!='V1' else list(actual.columns)
        np.testing.assert_allclose(eq[cols].astype(float),actual[cols].astype(float),atol=1e-8,rtol=0)
        m = next(x for x in REPORT['experiments'] if x['id']==key and x['window']==period)
        daily = eq.equity.pct_change()
        daily.iloc[0] = eq.equity.iloc[0]/100000-1
        np.testing.assert_allclose(eq.drawdown,eq.equity/eq.equity.cummax().clip(lower=100000)-1,atol=1e-9)
        pnl = pd.DataFrame(data['trades']).pnl
        assert len(pnl)==m['trades']
        for k,v in dict(net=eq.equity.iloc[-1]/100000-1,dd=eq.drawdown.min(),
                        invested=(1-eq.cash/eq.equity).mean(),sharpe=daily.mean()/daily.std()*np.sqrt(252),
                        pf=pnl[pnl>0].sum()/-pnl[pnl<0].sum(),win=(pnl>0).mean()).items():
            assert m[k]==pytest.approx(v,abs=1e-8)
        for col in ['equity','benchmark','equal_weight']:
            months = eq[col].groupby(eq.index.str[:7]).last()
            returns = [x['net'] for x in REPORT['monthly'] if x['id']==key and x['month'] in months.index] if col=='equity' else [x[col] for x in REPORT[period]]
            np.testing.assert_allclose(months,100000*np.cumprod(1+np.array(returns)),atol=.001,rtol=0)
            years = eq[col].groupby(eq.index.str[:4]).last()
            annual = [x[col] for x in REPORT['annual'] if x['id']==key and str(x['year']) in years.index]
            np.testing.assert_allclose(years,100000*np.cumprod(1+np.array(annual)),atol=.001,rtol=0)
        nav = eq.cash.copy()
        for symbol in SYMS:
            rows = pd.DataFrame(data['series'][symbol]).set_index('date')
            assert rows.index.equals(eq.index)
            prices = raw[symbol]
            cols = ['Open','High','Low','Close','Volume']
            np.testing.assert_allclose(rows[cols],prices.loc[dates,cols],rtol=0,atol=1e-8)
            for k,span in [('fast',20),('slow',50)]:
                np.testing.assert_allclose(rows[k],prices.Close.ewm(span=span,adjust=False).mean().loc[dates],atol=1e-8)
            np.testing.assert_allclose(rows.change,prices.Close.pct_change().loc[dates],atol=1e-9)
            np.testing.assert_allclose(rows.atr,engine.factors(prices,raw[CFG['benchmark']]).loc[dates,'atr'],atol=1e-9)
            nav += rows.qty*rows.Close
            for x in rows.itertuples():
                assert x.score == pytest.approx(sum(getattr(x,k)*w for k,w in x.weights.items()),abs=1e-7)
                if x.action=='BUY':
                    e = eq.at[x.Index,'equity']
                    stop = x.Close-2*x.atr
                    unit = x.Close-stop+.002*(x.Close+stop)
                    q = int(min(.01*e/unit, .20*e/(1.002*x.Close),eq.at[x.Index,'cash']/(1.002*x.Close)))
                    assert x.plan==q and x.risk==pytest.approx(q*unit,abs=1e-6)
        np.testing.assert_allclose(nav,eq.equity,atol=1e-6,rtol=0)

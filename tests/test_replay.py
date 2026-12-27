import numpy as np
import pandas as pd
import pytest
import engine
from engine import simulate

pytestmark = pytest.mark.skipif(
    not all((engine.ROOT/'data/raw'/(s.strip('^')+'.csv')).is_file()
            for s in engine.STRATEGY['symbols']+[engine.STRATEGY['benchmark']]),
    reason='Local price snapshot unavailable. See README for authorized downloads.')


def test_research_window_and_accounting():
    import engine,json
    cfg=json.loads((engine.ROOT/'config.json').read_text())
    data=engine.load_prices(cfg)
    assert all(f.index.max().year==2024 for f in data.values())
    feats=engine.prepare(data,cfg,'volume')
    args=(data,feats,cfg,*cfg['development'])
    eq,t,_=simulate(*args)
    quiet,_,_=simulate(*args,log_signals=False)
    pd.testing.assert_frame_equal(eq,quiet)
    assert np.isclose(eq.equity.iloc[-1]-cfg['initial_capital'],t.pnl.sum())
    assert eq.cash.min()>=0
    b=data[cfg['benchmark']].Close.loc[eq.index]
    assert np.allclose(eq.benchmark,cfg['initial_capital']*b/b.iloc[0])


def test_saved_candidate_replay():
    import engine
    for period in ['development','validation']:
        cfg=engine.STRATEGY
        start,end=cfg[period]
        data=engine.load_prices(cfg,end)
        eq,t,_=simulate(data,engine.prepare(data,cfg),cfg,start,end)
        path=engine.ROOT/'results/research/volume'/period
        if not all((path/name).exists() for name in ('equity.csv','trades.csv')):
            pytest.skip('Generate local development and validation ledgers first')
        expected=pd.read_csv(path/'equity.csv',index_col='date',parse_dates=True)
        pd.testing.assert_frame_equal(eq,expected,check_freq=False)
        assert np.allclose(t.pnl,pd.read_csv(path/'trades.csv').pnl)

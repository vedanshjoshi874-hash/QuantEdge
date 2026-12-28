import numpy as np
import pandas as pd
import pytest
from .model import CFG, FACTORS, SYMS, grid, inputs, rank_key, simulate, size, weights
from .research import choose


def test_grid_and_weights():
    rules=list(grid())
    assert len(set(r['id'] for r in rules))==len(rules)==30
    for r in rules:
        for regime in ['bear','bull','sideways']:
            w=weights(r['profile'],regime)
            assert tuple(w)==FACTORS and len(w)==5 and 'resilience' in w
            assert sum(w.values())==pytest.approx(1)


def test_prefix_independence():
    idx=pd.bdate_range('2021-01-01',periods=300)
    price=100+np.arange(300)*.05+np.sin(np.arange(300))
    f=pd.DataFrame(dict(Open=price,Close=price,High=price+1,Low=price-1,Volume=100.,Dividends=0.),index=idx)
    def run(frame):
        return pd.DataFrame.from_dict(inputs({s:frame for s in SYMS+[CFG['benchmark']]})[SYMS[0]],orient='index')
    pd.testing.assert_frame_equal(run(f).iloc[:240],run(f.iloc[:240]))


def test_sizing_and_priority():
    assert size(100000,100000,100,2,.002)[0]==199
    assert size(100000,0,100,2,.002)[0]==0
    assert rank_key('X',16,.03,True)<rank_key('Y',19,-.01,True)
    assert rank_key('X',16,.03,False)>rank_key('Y',19,-.01,False)
    assert choose([dict(id='z',score=9,eligible=False),dict(id='a',score=1,eligible=True)])['id']=='a'


def test_rotation_next_open_and_gap():
    dates=pd.bdate_range('2024-01-01',periods=6)
    frames={s:{d:dict(**{k:30. for k in FACTORS},relative=i/100,regime='bull',atr=2.,
                         Open=100.,High=101.,Low=99.,Close=100.,Dividends=0.) for d in dates}
            for i,s in enumerate(SYMS)}
    frames[SYMS[-1]][dates[2]].update(Open=90.,Low=89.,Close=90.)
    r=next(x for x in grid() if x['id']=='B01')
    e,t,_=simulate(frames,dates,r)
    assert e.positions.max()==2
    assert set(t.symbol)==set(SYMS[-2:])
    assert t.entry.unique().tolist()==['2024-01-02']
    assert t.iloc[0].why=='Gap stop' and t.iloc[0].fill==90
    assert t.pnl.sum()==pytest.approx(e.equity.iloc[-1]-100000)

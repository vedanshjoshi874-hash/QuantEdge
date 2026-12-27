import numpy as np
import pandas as pd
import pytest
import engine


def bars(days, price=100.):
    return pd.DataFrame(dict(Open=price,High=price+1,Low=price-1,Close=price,
                             Volume=1000.,Dividends=0.),index=days)


def test_resilience_down_days_only():
    idx=pd.bdate_range('2023-01-01',periods=61)
    b=bars(idx)
    f=bars(idx)
    b['Close']=100*np.cumprod([1.]+[.99,1.01]*30)
    f['Close']=100*np.cumprod([1.]+[.995,1.02]*30)
    # 30 declines, each outperforming by 0.5 percentage points.
    assert engine.factors(f,b).resilience.iloc[-1]==pytest.approx(50)
    b['Close']=100.
    assert np.isnan(engine.factors(f,b).resilience.iloc[-1])


def simulate_case(next_gap=False):
    days=pd.to_datetime(['2024-01-29','2024-01-30','2024-01-31','2024-02-01','2024-02-02'])
    cfg=engine.STRATEGY
    data={s:bars(days) for s in cfg['symbols']+[cfg['benchmark']]}
    feats={}
    for i,s in enumerate(cfg['symbols']):
        x=pd.DataFrame(50.,index=days,columns=list(engine.BASE))
        x['atr']=2.
        feats[s]=x
        if i==4 and next_gap:
            data[s].loc[days[3],['Open','Low']]=90.
    return days,data,feats,cfg


@pytest.mark.parametrize('drop,expected',[(8,'monthly loss limit'),(16,'portfolio drawdown limit')])
def test_month_end_halt(drop,expected):
    # Existing stops must not fill first. Large entry-day gains build an equity peak.
    days,data,feats,cfg=simulate_case()
    for s in cfg['symbols']:
        data[s].loc[days[1],['High','Close']]=[121.,120.]
        feats[s].loc[days[1],'atr']=15.
        data[s].loc[days[2],['Open','High','Low','Close']]=[120.,121.,119-drop,120-drop]
        data[s].loc[days[3],['Open','High','Low','Close']]=[110.,111.,109.,110.]
    # Establish the calendar baseline at the high, then fall at January month-end.
    dates=pd.to_datetime(['2023-12-28','2023-12-29','2024-01-31','2024-02-01','2024-02-02'])
    for frame in [*data.values(),*feats.values()]:
        frame.index=dates
    eq,t,sig=engine.simulate(data,feats,cfg,dates[0],dates[-1])
    assert eq.monthly_halt.iloc[2]
    assert eq.risk_halt.iloc[2]==(drop==16)
    assert set(sig[sig.date==dates[2]].exit_reason)=={expected}
    assert set(t.reason)=={expected}
    assert t.exit_score.isna().all()
    assert set(t.exit_date)=={dates[3]}


def test_trailing_allocation_gap_and_score():
    days,data,feats,cfg=simulate_case(next_gap=True)
    a,b,c,d,e=cfg['symbols']
    data[a].loc[days[1],['High','Close']]=[111.,110.]
    data[a].loc[days[2],['Open','High','Low','Close']]=[109.,110.,105.,107.]
    feats[a].loc[days[2],list(engine.BASE)]=10.
    for sym in [b,e]:
        feats[sym].loc[days[2],list(engine.BASE)]=-5.
    _,tr,_=engine.simulate(data,feats,cfg,days[0],days[-1])
    t=tr.set_index('symbol')
    assert t.loc[a,'reason']=='trailing stop' and t.loc[a,'exit_price']==106
    assert t.loc[b,'exit_score']==pytest.approx(-5)
    assert t.loc[e,'reason']=='gap stop' and pd.isna(t.loc[e,'exit_score'])
    assert t.loc[c,'reason']=='end of period'
    assert t.loc[a,'quantity']==199
    assert (tr.entry_price*tr.quantity*1.002<=20000).all()


def test_basket_and_assumed_rate():
    idx=pd.bdate_range('2023-01-01',periods=3)
    a,b=bars(idx),bars(idx,50.)
    a['Dividends']=[10.,2.,0.]
    b['Close']=[50.,51.,52.]
    basket=engine.equal_weight({'A':a,'B':b},['A','B'],idx,1000,.002)
    assert basket.iloc[-1]==pytest.approx(1000-850*1.002+(400+9*52)*.998+8)
    r=pd.Series([.01,-.01])
    assert engine.sharpe_ratio(r)==0.
    assert engine.sharpe_ratio(r,.06)==pytest.approx(-(1.06**(1/252)-1)*np.sqrt(252)/np.sqrt(.0002))

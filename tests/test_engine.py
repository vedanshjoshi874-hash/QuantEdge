import numpy as np
import pandas as pd
from engine import BASE, factors, simulate, composite, metrics

def sample(n=200):
    d=pd.bdate_range('2023-01-01',periods=n); c=100+np.arange(n)*.1+np.sin(np.arange(n))*2
    f=pd.DataFrame(dict(Open=c,High=c+1,Low=c-1,Close=c,Volume=1000,Dividends=0),index=d)
    return f

def test_causal_factors():
    f=sample(); b=sample(); full=factors(f,b); short=factors(f.iloc[:170],b.iloc[:170]); pd.testing.assert_frame_equal(full.iloc[:170],short)

def test_next_open_cost_and_end_exit():
    f=sample(5); f.loc[:,['Open','High','Low','Close']]=[100.,101.,99.,100.]; feats=pd.DataFrame(100.,index=f.index,columns=list(BASE)); feats['atr']=2.
    cfg=dict(symbols=['X'],benchmark='B',initial_capital=100000)
    eq,t,s=simulate({'X':f,'B':f},{'X':feats},cfg,str(f.index[0].date()),str(f.index[-1].date()))
    assert t.iloc[0].entry_date==f.index[1]; assert t.iloc[0].exit_date==f.index[-1]; assert t.iloc[0].pnl<0; assert eq.iloc[-1].positions==0; assert np.isclose(eq.iloc[-1].equity-100000,t.pnl.sum()); assert metrics(eq,t,100000)['trade_count']==1

def test_gap_stop():
    f=sample(5); f.loc[:,['Open','High','Low','Close']]=[100.,101.,99.,100.]; f.loc[f.index[2],['Open','High','Low','Close']]=[90.,91.,89.,90.]; feats=pd.DataFrame(100.,index=f.index,columns=list(BASE)); feats['atr']=2.; cfg=dict(symbols=['X'],benchmark='B',initial_capital=100000)
    eq,t,s=simulate({'X':f,'B':f},{'X':feats},cfg,str(f.index[0].date()),str(f.index[-1].date())); assert t.iloc[0].reason=='gap stop'; assert t.iloc[0].exit_price==90

def test_missing_score():
    row=pd.Series({k:100 for k in BASE}); row['volume']=np.nan; assert np.isnan(composite(row,BASE))


def test_dividend_entitlement_sizing_and_fees():
    f=sample(4)
    f[['Open','High','Low','Close']]=[100.,101.,99.,100.]
    f['Dividends']=[0.,9.,2.,0.]
    x=pd.DataFrame(100.,index=f.index,columns=list(BASE))
    x['atr']=3.
    x.iloc[2,:5]=-100
    cfg=dict(symbols=['X'],benchmark='B',initial_capital=100000)
    eq,t,_=simulate({'X':f,'B':f},{'X':x},cfg,*f.index[[0,-1]])
    q=int(1000/(6+.002*194))
    assert t.quantity.tolist()==[q]
    assert t.reason.tolist()==['score exit']
    assert np.isclose(t.pnl.sum(),q*(2-.4))
    assert np.isclose(eq.equity.iloc[-1],100000+t.pnl.sum())


def test_factor_bounds_and_zero_volume():
    f=sample()
    f['Volume']=0
    scores=factors(f,sample())
    assert scores.volume.isna().all()
    assert scores[list(BASE)].abs().max().dropna().le(100).all()


def test_research_window_and_accounting():
    import engine,json
    cfg=json.loads((engine.ROOT/'config.json').read_text())
    data=engine.load_prices(cfg)
    assert all(f.index.max().year==2024 for f in data.values())
    feats=engine.prepare(data,cfg,'volume')
    args=(data,feats,cfg,*cfg['development'])
    eq,t,_=simulate(*args,buy=30,sell=0)
    quiet,_,_=simulate(*args,buy=30,sell=0,log_signals=False)
    pd.testing.assert_frame_equal(eq,quiet)
    assert np.isclose(eq.equity.iloc[-1]-cfg['initial_capital'],t.pnl.sum())
    assert eq.cash.min()>=0
    b=data[cfg['benchmark']].Close.loc[eq.index]
    assert np.allclose(eq.benchmark,cfg['initial_capital']*b/b.iloc[0])


def test_reviewed_configuration():
    import engine, json
    spec=json.loads((engine.ROOT/'results/research/candidate.json').read_text())
    assert spec==dict(weights=BASE,buy=engine.BUY,sell=engine.SELL,cost=engine.COST)
    assert BASE==dict(trend=.1,momentum=.2,volume=.2,volatility=.2,resilience=.3)
    assert (engine.BUY,engine.SELL,engine.COST)==(25,0,.002)


def test_threshold_boundaries():
    f=sample(5)
    f[['Open','High','Low','Close']]=[100.,101.,99.,100.]
    x=pd.DataFrame({k:[24.,25.,1.,0.,0.] for k in BASE},index=f.index)
    x['atr']=2.
    cfg=dict(symbols=['X'],benchmark='B',initial_capital=100000)
    _,t,s=simulate({'X':f,'B':f},{'X':x},cfg,*f.index[[0,-1]])
    assert s.decision.tolist()[:4]==['STAY OUT','BUY','HOLD','SELL']
    assert t.entry_date.tolist()==[f.index[2]]
    assert t.exit_date.tolist()==[f.index[4]]


def test_saved_candidate_replay():
    import engine
    for period in ['development','validation']:
        cfg=engine.STRATEGY
        start,end=cfg[period]
        data=engine.load_prices(cfg,end)
        eq,t,_=simulate(data,engine.prepare(data,cfg),cfg,start,end)
        path=engine.ROOT/'results/research/volume'/period
        expected=pd.read_csv(path/'equity.csv',index_col='date',parse_dates=True)
        pd.testing.assert_frame_equal(eq,expected,check_freq=False)
        assert np.allclose(t.pnl,pd.read_csv(path/'trades.csv').pnl)

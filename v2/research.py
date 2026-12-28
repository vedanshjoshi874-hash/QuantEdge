"""Run with python -m v2.research. No writes outside V2."""
import json
import hashlib
import subprocess
import numpy as np
import pandas as pd
import engine
from .model import CFG, FACTORS, ROOT, OUT, SYMS, grid, simulate, inputs

RULES={r['id']:r for r in grid()}
PERIODS=['development','validation','retrospective']


def write(name,rows):
    pd.DataFrame(rows).to_csv(OUT/(name+'.csv'),index=False)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(period):
    if period=='retrospective':
        directory=engine.ROOT/'data/holdout'
        meta=json.loads((engine.ROOT/'results/holdout/complete.json').read_text())
        for s,v in meta['snapshot']['hashes'].items():
            if digest(directory/(s.replace('^','')+'.csv'))!=v:
                raise ValueError('V1 input fingerprint differs')
        return engine.load_prices(CFG,CFG[period][1],directory=directory)
    return engine.load_prices(CFG,CFG[period][1])


def references(data,start,end):
    b=data[CFG['benchmark']].Close.loc[start:end]
    return pd.DataFrame(dict(benchmark=100000*b/b.iloc[0],
        equal_weight=engine.equal_weight(data,SYMS,b.index,100000,CFG['cost'])))


def measure(eq,t):
    m=engine.metrics(eq,t,100000)
    a=eq[['equity','benchmark','equal_weight']].groupby(eq.index.year).last()
    a=a/a.shift(fill_value=100000)-1
    annual={str(y):float(v) for y,v in a.equity.items()}
    gaps=(a.equity-a.benchmark)*100
    dd=m['max_drawdown']
    n=len(a)
    sr=m['sharpe']
    score=gaps.median()+.5*gaps.min()+50*(a.equity-a.equal_weight).median()+4*(sr if sr is not None else -100)+100*dd-.1*len(t)/n
    end=eq.drawdown.idxmin()
    row=dict(net=m['net_return'],nifty=m['benchmark_return'],basket=m['equal_weight_return'],
        gap=m['net_return']-m['benchmark_return'],dd=dd,trough=str(end.date()),
        sharpe=sr,pf=m['profit_factor'],trades=len(t),invested=m['avg_invested'],
        win=m['win_rate'],halts=int(eq.risk_halt.sum()),**annual)
    return row,m['monthly_returns'],a,dict(score=score,eligible=len(t)>=8*n and sr is not None and dd>=-.10)


def choose(rows):
    ordered=sorted(rows,key=lambda x:(not x['eligible'],-x['score'],x['id']))
    return ordered[0]


def run():
    if subprocess.check_output(['git','branch','--show-current'],text=True).strip()!='research/v2':
        raise RuntimeError('Requires research/v2')
    if (OUT/'lock.json').exists():
        raise RuntimeError('Archive this V2 experiment before repeating it')
    subprocess.run(['sha256sum','-c','v2/protocol.sha256'],check=True)
    write('grid',RULES.values())
    data=load('development')
    feats=inputs(data)
    folds=[]
    for y in (2023,2024):
        train=references(data,'2022',str(y-1))
        test=references(data,str(y),str(y))
        sample=[]
        for key,rule in RULES.items():
            eq,t,_=simulate(feats,train.index,rule)
            row,_,_,rank=measure(eq.join(train),t)
            sample.append(dict(id=key,**row,**rank))
        write(f'train_to_{y-1}',sample)
        best=choose(sample)
        eq,t,_=simulate(feats,test.index,RULES[best['id']])
        row,*_=measure(eq.join(test),t)
        folds.append(dict(year=y,id=best['id'],train_eligible=best['eligible'],**row))
    write('walk_forward',folds)
    allrows=[]; months=[]; annual=[]; exits=[]; ranks=[]
    for period in PERIODS:
        if period!='development':
            data=load(period)
            feats=inputs(data)
        ref=references(data,*CFG[period])
        source=engine.ROOT/('results/holdout' if period=='retrospective' else 'results/research/volume/'+period)
        old=pd.read_csv(source/'equity.csv',index_col='date',parse_dates=True)
        ledger=pd.read_csv(source/'trades.csv')
        assert old.index.equals(ref.index) and np.allclose(old[ref.columns],ref)
        for key in ['V1',*RULES]:
            if key=='V1':
                eq=old
                t=ledger.rename(columns={'reason':'why'}).copy()
                t['sessions']=[1+len(eq.loc[a:b])-1 for a,b in zip(t.entry_date,t.exit_date)]
            else:
                eq,t,_=simulate(feats,ref.index,RULES[key])
                eq=eq.join(ref)
            row,monthly,a,rank=measure(eq,t)
            if key=='V1':
                official=json.loads((source/'metrics.json').read_text())
                assert np.isclose(row['net'],official['net_return'])
            allrows.append(dict(id=key,window=period,**row))
            for month,ret in monthly.items():
                months.append(dict(id=key,month=month,net=ret))
            for year,vals in a.iterrows():
                annual.append(dict(id=key,year=year,**vals))
            if period=='development':
                if key!='V1': ranks.append(dict(id=key,**row,**rank))
                wins=t[t.pnl>0]
                exits.append(dict(id=key,winning_sessions=wins.sessions.median(),mean_winner=wins.pnl.mean(),
                    trailing=int((t.why.str.lower()=='trailing stop').sum()),winning_trades=len(wins)))
        if period=='development':
            best=choose(ranks)
            reps={f:choose([x for x in ranks if x['id'][0]==f])['id'] for f in 'ABCD'}
            lock=dict(overall=best['id'],families=reps,source={s:digest(ROOT/s) for s in ['config.json','model.py','research.py']})
            write('selection',ranks)
            write('exits',exits)
            (OUT/'lock.json').write_text(json.dumps(lock,indent=2))
            print('Development lock',lock,flush=True)
            rule=RULES[best['id']]
            diagnostic=[]
            for fee,omit in [(i/10000,None) for i in (0,10,20,30,40)]+[(.002,k) for k in FACTORS]:
                eq,t,sigs=simulate(feats,ref.index,rule,cost=fee,omit=omit,detail=fee==.002 and not omit)
                row,*_=measure(eq.join(ref),t)
                diagnostic.append(dict(id=rule['id'],bps=round(fee*10000),removed=omit or 'none',**row))
                if sigs:
                    sf=pd.DataFrame(sigs)
                    stats=[]
                    for k in FACTORS:
                        v=sf[k]*sf.weights.map(lambda w:w[k])
                        stats.append(dict(factor=k,raw_sd=sf[k].std(),weighted_sd=v.std(),mean_buy=v[sf.action=='BUY'].mean()))
                    write('contributions',stats)
            write('diagnostics',diagnostic)
            neighbors=[]
            for candidate in RULES.values():
                if rule['id'][0]!=candidate['id'][0]: continue
                changed=[k for k in rule if k!='id' and rule[k]!=candidate[k]]
                if len(changed)==1:
                    neighbors.append(dict(axis=changed[0],**next(r for r in ranks if r['id']==candidate['id'])))
            write('neighbors',neighbors)
        print(period,'complete',flush=True)
    write('experiments',allrows)
    write('monthly',months)
    write('annual',annual)


if __name__=='__main__':
    run()

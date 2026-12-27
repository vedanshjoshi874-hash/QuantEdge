import itertools
import json
import numpy as np
import pandas as pd
from pathlib import Path
import engine

ROOT = Path(__file__).resolve().parent

weight_sets = {
    "original": {
        "trend": 0.25,
        "momentum": 0.20,
        "volume": 0.15,
        "volatility": 0.15,
        "resilience": 0.25
    },
    "equal": {
        "trend": 0.20,
        "momentum": 0.20,
        "volume": 0.20,
        "volatility": 0.20,
        "resilience": 0.20
    },
    "resilience_focus": {
        "trend": 0.15,
        "momentum": 0.15,
        "volume": 0.20,
        "volatility": 0.20,
        "resilience": 0.30
    },
    "low_trend": {
        "trend": 0.10,
        "momentum": 0.20,
        "volume": 0.20,
        "volatility": 0.20,
        "resilience": 0.30
    }
}

combinations = list(itertools.product(
    [15, 20, 25, 30, 35, 40, 50],
    [-30, -15, 0, 10],
    weight_sets.keys()
))


def main():
    cfg=json.loads((ROOT/'config.json').read_text())
    start,end=cfg['development']
    if (start,end)!=('2022-01-01','2024-12-31'):
        raise ValueError('Unexpected development window')
    data=engine.load_prices(cfg,end)
    feats=engine.prepare(data,cfg,'volume')
    results=[]
    for buy,sell,name in combinations:
        eq,t,_=engine.simulate(data,feats,cfg,start,end,weight_sets[name],
                               buy=buy,sell=sell,log_signals=False)
        m=engine.metrics(eq,t,cfg['initial_capital'])
        annual=eq.equity.groupby(eq.index.year).last()
        results.append(dict(buy=buy,sell=sell,weights=name,trades=len(t),
            sharpe=m['sharpe'],drawdown=m['max_drawdown'],net=m['net_return'],
            worst_year=(annual/annual.shift(fill_value=cfg['initial_capital'])-1).min()))
    df=pd.DataFrame(results)
    df['eligible']=(df.trades>=30)&(df.drawdown>=-.10)&df.sharpe.notna()
    for i,r in df.iterrows():
        near=df[(df.weights==r.weights)&(
            ((df.buy==r.buy)&((df.sell-r.sell).abs()<=15)) |
            ((df.sell==r.sell)&((df.buy-r.buy).abs()<=5)))].drop(i)
        df.loc[i,'neighbors']=len(near)
        df.loc[i,'median_near']=near.sharpe.median()
        df.loc[i,'min_near']=near.sharpe.min()
        df.loc[i,'stable']=near.eligible.all()
    df['rank_score']=.4*df.sharpe+.4*df.median_near+.2*df.min_near
    out=ROOT/'results/research'
    out.mkdir(parents=True,exist_ok=True)
    df.to_csv(out/'grid.csv',index=False)
    pool=df[df.eligible & df.stable & (df.neighbors>=3)].sort_values(
        ['rank_score','worst_year','drawdown'],ascending=False)
    print(pool.head().to_string(index=False))
    if pool.empty:
        raise ValueError('No stable candidate')
    best=pool.iloc[0]
    spec=dict(buy=int(best.buy),sell=int(best.sell),weights=weight_sets[best.weights],
              cost=engine.COST)
    (out/'candidate.json').write_text(json.dumps(spec,indent=2))

if __name__=='__main__':
    main()

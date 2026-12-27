import argparse,json
from pathlib import Path
import pandas as pd
from engine import *

def main():
    p=argparse.ArgumentParser(); p.add_argument('--mode',choices=['volume'],default='volume'); p.add_argument('--period',choices=['development','validation','test'],default='development'); p.add_argument('--ablation',action='store_true'); p.add_argument('--cost',type=float,default=None); p.add_argument('--confirm-frozen',action='store_true'); a=p.parse_args()
    if a.period=='test' and not a.confirm_frozen: p.error('Freeze strategy and record a Git commit before using --confirm-frozen on the holdout.')
    cfg=json.loads((ROOT/'config.json').read_text())
    start,end=cfg[a.period]
    out=ROOT/'results/research'
    spec=json.loads((out/'candidate.json').read_text())
    if a.period=='test' and (a.cost is not None or a.ablation):
        p.error('Holdout requires unchanged candidate')
    if a.period!='test' and end>'2025-12-31':
        p.error('Invalid research window')
    cost=spec['cost'] if a.cost is None else a.cost
    if not 0<=cost<.05: p.error('Invalid per-side cost')
    weights=spec['weights']
    if any(cfg[k]!=spec[k] for k in ("weights","cost","buy","sell")):
        p.error("Configuration differs from reviewed candidate")
    if set(weights)!={"trend","momentum","volume","volatility","resilience"}: p.error('Expected five volume-mode factors')
    data=load_prices(cfg,end)
    feats=prepare(data,cfg,a.mode)
    out=out/a.mode/a.period
    if a.cost is not None: out=out/f'cost-{cost}'
    out.mkdir(parents=True,exist_ok=True)
    def run(w,fee):
        return simulate(data,feats,cfg,start,end,w,fee,buy=spec['buy'],sell=spec['sell'])
    initial=cfg['initial_capital']
    eq,tr,signals=run(weights,cost)
    report=metrics(eq,tr,initial)
    report.update(mode=a.mode,period=a.period,cost_per_side=cost,weights=weights,
                  buy=spec['buy'],sell=spec['sell'])
    for freq,name in [('Y','annual'),('M','monthly')]:
        levels=eq[['equity','benchmark']].groupby(eq.index.to_period(freq)).last()
        returns=levels/levels.shift(fill_value=initial)-1
        returns['excess']=returns.equity-returns.benchmark
        returns.to_csv(out/f'{name}.csv')
    eq.to_csv(out/'equity.csv'); tr.to_csv(out/'trades.csv',index=False); signals.to_csv(out/'signals.csv',index=False); (out/'metrics.json').write_text(json.dumps(report,indent=2,allow_nan=False))
    if a.ablation:
        rows=[dict(experiment='all five',**report)]
        for k in weights:
            w={n:v/(1-weights[k]) for n,v in weights.items() if n!=k}; e,t,_=run(w,cost); rows.append(dict(experiment=f'without {k}',**metrics(e,t,cfg['initial_capital'])))
        pd.DataFrame(rows).drop(columns=['monthly_returns','weights'],errors='ignore').to_csv(out/'ablation.csv',index=False)
        stress=[]
        for fee in [0,.001,.002,.003,.004]:
            e,t,_=run(weights,fee)
            stress.append(dict(bps=round(fee*10000),**metrics(e,t,initial)))
        pd.DataFrame(stress).drop(columns='monthly_returns').to_csv(out/'costs.csv',index=False)
    print(json.dumps(report,indent=2,allow_nan=False)); print(f'Saved to {out}')
if __name__=='__main__': main()

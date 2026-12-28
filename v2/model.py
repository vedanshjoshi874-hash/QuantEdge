"""V2 experiments. V1 is imported for indicators, risk constants and benchmarks."""
import json
from itertools import product
from pathlib import Path
import numpy as np
import pandas as pd
import engine

ROOT = Path(__file__).resolve().parent
CFG = json.loads((ROOT/'config.json').read_text())
FACTORS = tuple(engine.BASE)
SYMS = CFG['symbols']
OUT = ROOT/'results'


def grid():
    for family,axes in CFG['grid'].items():
        for n,params in enumerate(product(*axes.values()),1):
            rule = dict(id=f'{family}{n:02}',profile='static',entry=15,slots=5,review=1,age=0,exit='score')
            if family=='D':
                rule.update(review=5,age=5,exit='adaptive')
            rule.update(zip(axes,params))
            yield rule


def inputs(data):
    market=data[CFG['benchmark']].Close
    ratio=market.ewm(span=50,adjust=False).mean()/market.ewm(span=150,adjust=False,min_periods=150).mean()
    vol=market.pct_change().rolling(20).std()*np.sqrt(252)
    high=vol.expanding(min_periods=126).quantile(.8).shift()
    regime=pd.Series('sideways',index=market.index)
    regime[ratio>1.01]='bull'
    regime[(ratio<.99)|(vol>high)]='bear'
    frames={}
    for s in SYMS:
        f=data[s]
        z=engine.factors(f,data[CFG['benchmark']])
        z['relative']=f.Close.pct_change(20)-market.pct_change(20)
        z['fast']=f.Close.ewm(span=20,adjust=False).mean()
        z['slow']=f.Close.ewm(span=50,adjust=False).mean()
        z['regime']=regime
        frames[s]=z.join(f[['Open','High','Low','Close','Volume','Dividends']]).to_dict('index')
    return frames


def weights(profile,regime,omit=None):
    w=CFG['weights'][profile]
    w=w if profile=='static' else w[regime]
    values={k:v for k,v in zip(FACTORS,w) if k!=omit}
    return {k:v/sum(values.values()) for k,v in values.items()}


def rank_key(symbol,score,relative,rotate):
    if rotate:
        return (-int(score//5),-relative,-score,symbol)
    return (-score,symbol)


def size(equity,cash,price,atr,cost):
    d=2*atr
    if not 0<d<price:
        return 0,0.
    risk=d+cost*(2*price-d)
    return int(min(equity*engine.RISK/risk, min(equity*engine.CAP,cash)/(price*(1+cost)))),risk


def simulate(frames,dates,rule,cost=CFG['cost'],omit=None,detail=False):
    cash=peak=base=float(CFG['initial_capital'])
    month=None
    blocked=halt=False
    positions,orders={},{}
    trades,curve,signals=[],[],[]
    rotate=rule['id'][0] in 'BD'
    profiles={r:weights(rule['profile'],r,omit) for r in ('bull','bear','sideways')}
    for i,date in enumerate(dates):
        if date.month!=month:
            month=date.month
            base=curve[-1]['equity'] if curve else cash
            blocked=False
        day={s:frames[s][date] for s in SYMS}
        regime=day[SYMS[0]]['regime']
        def equity(field):
            return cash+sum(pos['qty']*day[s][field] for s,pos in positions.items())
        def close(s,price,why):
            nonlocal cash
            pos=positions.pop(s)
            proceeds=pos['qty']*price*(1-cost)
            cash+=proceeds
            trades.append(dict(symbol=s,entry=pos['date'],exit=str(date.date()),qty=pos['qty'],
                price=pos['price'],fill=price,pnl=proceeds+pos['income']-pos['paid'],
                sessions=i-pos['start']+1,why=why,basis=pos['basis']))
        def limits(e):
            nonlocal halt,blocked
            halt |= e<=peak*(1-engine.DD_LIMIT)
            blocked |= e<=base*(1-engine.MONTH_LIMIT)
            return 'Portfolio drawdown' if halt else 'Monthly limit' if blocked else ''
        for s,pos in list(positions.items()):
            credit=pos['qty']*day[s]['Dividends']
            cash+=credit
            pos['income']+=credit
            o=day[s]['Open']
            if o<=pos['stop']:
                close(s,o,'Gap stop')
            elif orders.get(s,{}).get('action')=='SELL':
                close(s,o,orders[s]['reason'])
        breach=limits(equity('Open'))
        if breach:
            for s in list(positions):
                close(s,day[s]['Open'],breach)
        if not breach and i<len(dates)-1:
            for s in sorted((s for s in orders if orders[s]['action']=='BUY'),key=lambda s:orders[s]['rank']):
                if s in positions or len(positions)>=rule['slots']:
                    continue
                x=orders[s]
                price=day[s]['Open']
                qty,_=size(equity('Open'),cash,price,x['atr'],cost)
                if qty<1:
                    continue
                paid=qty*price*(1+cost)
                cash-=paid
                stop=price-2*x['atr']
                positions[s]=dict(qty=qty,price=price,paid=paid,stop=stop,initial=stop,start=i,
                    date=str(date.date()),basis=x['reason'],income=0.)
        orders={}
        for s,pos in list(positions.items()):
            if day[s]['Low']<=pos['stop']:
                close(s,pos['stop'],'Trailing stop' if pos['stop']>pos['initial'] else 'Initial stop')
            elif i==len(dates)-1:
                close(s,day[s]['Close'],'Window end')
        e=equity('Close')
        peak=max(e,peak)
        breach=limits(e)
        assert cash>=-1e-7 and len(positions)<=rule['slots']
        curve.append(dict(date=date,equity=e,cash=cash,positions=len(positions),drawdown=e/peak-1,
                          monthly_halt=blocked,risk_halt=halt))
        w=profiles[regime]
        scores={s:sum(row[k]*v for k,v in w.items()) for s,row in day.items()}
        review=i%rule['review']==0
        eligible=[s for s in SYMS if scores[s]>=rule['entry'] or (s in positions and scores[s]>0)]
        eligible.sort(key=lambda s:rank_key(s,scores[s],day[s]['relative'],rotate))
        for s,row in day.items():
            score=scores[s]
            held=positions.get(s)
            rank=eligible.index(s)+1 if s in eligible else 0
            action='STAY OUT'
            reason='Score below entry threshold'
            if held:
                age=i-held['start']+1
                mult=1.5 if rule['exit']=='adaptive' and regime=='bear' else 2
                held['stop']=max(held['stop'],row['Close']-mult*row['atr'])
                why=breach
                if not why:
                    if rule['exit']=='reversal':
                        if row['fast']<row['slow']: why='EMA20 below EMA50'
                    elif score<=(-10 if rule['exit']=='patient' else 0): why=f'Score exit {score:+.1f}'
                    elif rule['exit']=='time' and age>=30: why='30 sessions held'
                if not why and rotate and review and age>=rule['age'] and s not in eligible[:rule['slots']]:
                    why='Outside rotation ranks'
                action='SELL' if why else 'HOLD'
                reason=why or 'Existing long · no exit rule triggered'
            elif breach: reason=breach
            elif i==len(dates)-1: reason='Window closed · positions liquidated'
            elif not review: reason='Between scheduled reviews'
            elif rank and rank<=rule['slots']:
                action='BUY'
                reason=f"{regime.title()} · score {score:+.1f} ≥ {rule['entry']} · priority {rank}"
            elif rank: reason='Outside rotation ranks'
            if action in ('BUY','SELL'):
                orders[s]=dict(action=action,reason=reason,rank=rank,atr=row['atr'])
            if detail:
                q,risk=size(e,cash,row['Close'],row['atr'],cost)
                signals.append(dict(symbol=s,date=str(date.date()),score=score,action=action,reason=reason,
                    rank=rank,weights=w,qty=held['qty'] if held else 0,
                    stop=held['stop'] if held else None,plan=q if action=='BUY' else 0,
                    risk=q*risk if action=='BUY' else None,**row))
    eq=pd.DataFrame(curve).set_index('date')
    ledger=pd.DataFrame(trades,columns=['symbol','entry','exit','qty','price','fill','pnl','sessions','why','basis'])
    assert np.isclose(eq.equity.iloc[-1]-CFG['initial_capital'],ledger.pnl.sum())
    return eq,ledger,signals

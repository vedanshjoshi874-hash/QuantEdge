"""QuantEdge: daily, long-only, research-only portfolio simulator."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from download_data import validate

ROOT = Path(__file__).resolve().parent
STRATEGY = json.loads((ROOT/'config.json').read_text())
BASE = STRATEGY['weights']
COST = STRATEGY['cost']
RISK = .01
CAP = .20
BUY = STRATEGY['buy']
SELL = STRATEGY['sell']
MONTH_TARGET = .02
MONTH_LIMIT = .05
DD_LIMIT = .10


def load_prices(cfg, end=None):
    from io import StringIO
    end = end or cfg['development'][1]
    data = {}
    for s in cfg['symbols']+[cfg['benchmark']]:
        path = ROOT/'data/raw'/f'{s.replace("^", "")}.csv'
        with path.open() as source:
            rows = [next(source)]
            for line in source:
                if line[:10] > end:
                    break
                rows.append(line)
        f = pd.read_csv(StringIO(''.join(rows)), parse_dates=['Date'], index_col='Date')
        if f.empty or abs((pd.Timestamp(end)-f.index[-1]).days)>7:
            raise ValueError(f'{s}: incomplete history')
        validate(f)
        data[s] = f
    dates = data[cfg['benchmark']].index
    for s, f in data.items():
        if not dates.equals(f.index):
            raise ValueError(f'{s}: date mismatch vs benchmark: missing {len(dates.difference(f.index))}, extra {len(f.index.difference(dates))}. Inspect and correct source; do not silently drop sessions.')
    return data


def factors(f, benchmark):
    c, h, l, v = f.Close, f.High, f.Low, f.Volume
    r = c.pct_change(); br = benchmark.Close.pct_change().reindex(f.index)
    ema20 = c.ewm(span=20, adjust=False, min_periods=20).mean()
    ema50 = c.ewm(span=50, adjust=False, min_periods=50).mean()
    tr = pd.concat([h-l, (h-c.shift()).abs(), (l-c.shift()).abs()],axis=1).max(axis=1)
    atr = tr.ewm(alpha=1/14, adjust=False, min_periods=14).mean()
    gain = c.diff().clip(lower=0).ewm(alpha=1/14, adjust=False, min_periods=14).mean()
    loss = (-c.diff().clip(upper=0)).ewm(alpha=1/14, adjust=False, min_periods=14).mean()
    rsi = (100-100/(1+gain/loss)).mask((gain==0)&(loss==0),50)
    vol = atr/c
    pct = vol.rolling(126,min_periods=126).rank(pct=True)
    # Down-market excess returns averaged across down days in the last 60 sessions.
    down = br<0
    count = down.rolling(60,min_periods=60).sum()
    excess = (r-br).where(down,0).rolling(60,min_periods=60).sum()/count.where(count>=5)
    scores = pd.DataFrame(index=f.index)
    scores['trend'] = ((ema20/ema50-1)*2000).clip(-100,100)
    scores['momentum'] = ((rsi-50)*2*.5 + (c.pct_change(10)*1000).clip(-100,100)*.5).clip(-100,100)
    scores['volume'] = (np.sign(r)*(v/v.rolling(20,min_periods=20).median().shift(1).replace(0,np.nan)-1).clip(0,2)*50).clip(-100,100)
    scores['volatility'] = (100-200*(126*pct-1)/125).clip(-100,100)
    scores['resilience'] = (excess*10000).clip(-100,100)
    scores['atr'] = atr
    return scores


def prepare(data, cfg, mode='volume'):
    if mode != 'volume':
        raise ValueError('Only volume confirmation is supported')
    return {s: factors(data[s], data[cfg['benchmark']]) for s in cfg['symbols']}


def composite(row, weights):
    vals = row[list(weights)]
    if vals.isna().any() or not np.isfinite(vals.to_numpy(dtype=float)).all(): return np.nan
    return float(sum(vals[k]*w for k,w in weights.items()))


def simulate(data, feats, cfg, start, end, weights=None, cost=COST, *, buy=BUY, sell=SELL, log_signals=True):
    weights = BASE if weights is None else weights
    if not np.isclose(sum(weights.values()),1): raise ValueError('weights must sum to one')
    symbols=cfg['symbols']; dates=data[cfg['benchmark']].loc[start:end].index
    if len(dates)<2: raise ValueError('Insufficient sessions')
    records = {}
    for s in symbols:
        frame = feats[s].loc[dates]
        scores = sum(frame[k]*w for k,w in weights.items())
        records[s] = frame.assign(score=scores).to_dict('records')
    cash=float(cfg['initial_capital']); initial=cash; peak=cash; month_base=cash; month=None
    holdings={}; pending={}; trades=[]; curve=[]; signals=[]; blocked=False; hard_stop=False
    def equity(day, field):
        return cash+sum(p['qty']*data[s].at[day,field] for s,p in holdings.items())
    def close(s, day, price, reason):
        nonlocal cash
        p=holdings.pop(s); proceeds=p['qty']*price*(1-cost); cash+=proceeds
        trades.append(dict(symbol=s,entry_date=p['date'],exit_date=day,entry_price=p['price'],exit_price=price,quantity=p['qty'],pnl=proceeds+p['dividends']-p['paid'],reason=reason,entry_reason=p['reason']))
    for i,d in enumerate(dates):
        m=d.to_period('M')
        if month!=m:
            month=m; month_base=curve[-1]['equity'] if curve else initial; blocked=False
        # Dividend entitlement: positions held through preceding close. Provider's split-adjusted share basis assumed.
        for s,p in holdings.items():
            dividend=float(data[s].loc[d].get('Dividends',0))
            if np.isfinite(dividend) and dividend>0:
                amount=p['qty']*dividend; cash+=amount; p['dividends']+=amount
        # Stops on gaps and queued sells execute before new orders.
        for s in list(holdings):
            o=float(data[s].at[d,'Open']); p=holdings[s]
            if o<=p['stop']: close(s,d,o,'gap stop')
            elif hard_stop or blocked: close(s,d,o,'portfolio/month limit')
            elif pending.get(s,{}).get('action')=='SELL': close(s,d,o,'score exit')
        # Recheck limits at open, before placing new orders.
        e=equity(d,'Open')
        if e<=peak*(1-DD_LIMIT): hard_stop=True
        if e<=month_base*(1-MONTH_LIMIT): blocked=True
        if hard_stop or blocked:
            for s in list(holdings): close(s,d,float(data[s].at[d,'Open']),'portfolio/month limit')
        candidates=sorted(((s,x) for s,x in pending.items() if x['action']=='BUY'),key=lambda sx:(-sx[1]['score'],sx[0]))
        for s,x in candidates:
            if s in holdings or hard_stop or blocked or len(holdings)>=5 or i==len(dates)-1: continue
            price=float(data[s].at[d,'Open']); distance=2*x['atr']; e=equity(d,'Open')
            if not np.isfinite(distance) or distance<=0 or distance>=price: continue
            risk_per_share=distance+cost*(2*price-distance)
            qty=int(min(e*RISK/risk_per_share,e*CAP/(price*(1+cost)),cash/(price*(1+cost))))
            if qty<1: continue
            paid=qty*price*(1+cost); cash-=paid
            holdings[s]=dict(qty=qty,price=price,stop=price-distance,paid=paid,date=d,dividends=0.,reason=x['reason'])
        pending={}
        # Existing stop levels are known at open. Trailing stops update only after today's close.
        for s in list(holdings):
            p=holdings[s]; row=data[s].loc[d]
            if row.Low<=p['stop']: close(s,d,p['stop'],'intraday stop')
        if i==len(dates)-1:
            for s in list(holdings): close(s,d,float(data[s].at[d,'Close']),'end of period')
        e=equity(d,'Close'); peak=max(peak,e)
        if e<=peak*(1-DD_LIMIT): hard_stop=True
        if e<=month_base*(1-MONTH_LIMIT): blocked=True
        curve.append(dict(date=d,equity=e,cash=cash,drawdown=e/peak-1,positions=len(holdings),risk_halt=hard_stop,monthly_halt=blocked))
        for s in symbols:
            row=records[s][i]
            score=row['score']
            reason='; '.join(f'{k}={row[k]:+.1f} ({row[k]*w:+.1f} weighted)' for k,w in weights.items()) if log_signals else ''
            action='STAY OUT'
            if s in holdings:
                if hard_stop or blocked or (np.isfinite(score) and score<=sell): action='SELL'
                else: action='HOLD'
                if np.isfinite(row['atr']): holdings[s]['stop']=max(holdings[s]['stop'],float(data[s].at[d,'Close'])-2*row['atr'])
            elif not hard_stop and not blocked and np.isfinite(score) and score>=buy: action='BUY'
            if log_signals: signals.append(dict(date=d,symbol=s,score=score,decision=action,reason=reason,**{k:row[k] for k in weights}))
            if action in ('BUY','SELL'): pending[s]=dict(action=action,score=score,atr=row['atr'],reason=reason)
    eq=pd.DataFrame(curve).set_index('date')
    eq['benchmark']=initial*data[cfg['benchmark']].loc[dates,'Close']/data[cfg['benchmark']].at[dates[0],'Close']
    return eq,pd.DataFrame(trades,columns=['symbol','entry_date','exit_date','entry_price','exit_price','quantity','pnl','reason','entry_reason']),pd.DataFrame(signals)


def metrics(eq,trades,initial):
    values=eq.equity; daily=values.pct_change(); daily.iloc[0]=values.iloc[0]/initial-1
    monthly=values.groupby(values.index.to_period('M')).last(); monthly=monthly/monthly.shift(fill_value=initial)-1
    pnl=trades.pnl; wins=pnl[pnl>0].sum(); losses=-pnl[pnl<0].sum(); years=(eq.index[-1]-eq.index[0]).days/365.25
    return dict(net_return=float(values.iloc[-1]/initial-1),cagr=float((values.iloc[-1]/initial)**(1/years)-1) if years>0 else None,max_drawdown=float(eq.drawdown.min()),sharpe=float(daily.mean()/daily.std()*np.sqrt(252)) if daily.std()>0 else None,win_rate=float((pnl>0).mean()) if len(pnl) else None,trade_count=len(pnl),profit_factor=float(wins/losses) if losses>0 else None,benchmark_return=float(eq.benchmark.iloc[-1]/initial-1),target_months=int((monthly>=MONTH_TARGET).sum()),months=len(monthly),monthly_returns={str(k):float(v) for k,v in monthly.items()})

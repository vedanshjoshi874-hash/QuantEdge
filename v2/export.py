"""Explicit private chart export and a separate allowlisted public report."""
import argparse
import json
from pathlib import Path
import pandas as pd
import numpy as np
from .model import CFG, SYMS, ROOT, OUT, FACTORS, inputs, simulate
from .research import RULES, PERIODS, load, references, digest


def records(df):
    return json.loads(df.to_json(orient='records',date_format='iso',double_precision=10))


def save(path,data):
    path.write_text(json.dumps(data,allow_nan=False,separators=(',',':')))


def export(private=False):
    lock=json.loads((OUT/'lock.json').read_text())
    assert all(digest(ROOT/k)==v for k,v in lock['source'].items())
    summary={'lock':lock,'config':CFG,'factors':FACTORS,'rules':RULES}
    for name in ('annual','experiments','diagnostics','contributions','neighbors','walk_forward','monthly','exits'):
        summary[name]=records(pd.read_csv(OUT/(name+'.csv')))
    for period in PERIODS:
        v1=Path('results/holdout' if period=='retrospective' else 'results/research/volume/'+period)
        summary[period]=records(pd.read_csv(v1/'monthly.csv'))
    portfolio = ROOT/'portfolio/results'
    summary['portfolio'] = {name: records(pd.read_csv(portfolio/(name+'.csv')))
                            for name in ['grid', *PERIODS]}
    official = json.loads(Path('results/research/candidate.json').read_text())
    assert list(official['weights']) == list(FACTORS)
    assert np.allclose(list(official['weights'].values()), np.array(CFG['weights']['static'])/100)
    summary['rules']['V1'] = dict(id='V1', profile='static', entry=official['buy'],
                                  sell=official['sell'], exit='score', slots=5, review=1, age=0)
    save(ROOT.parent/'frontend/public/research.json',summary)
    if not private:
        return
    directory=ROOT/'private'
    directory.mkdir(exist_ok=True)
    for period in PERIODS:
        data=load(period)
        feats=inputs(data)
        ref=references(data,*CFG[period])
        for key in lock['families'].values():
            eq,tr,sigs=simulate(feats,ref.index,RULES[key],detail=True)
            expected=next(r for r in summary['experiments'] if r['window']==period and r['id']==key)
            assert abs(eq.equity.iloc[-1]/100000-1-expected['net'])<1e-9
            assert len(tr)==expected['trades']
            e=eq.join(ref).reset_index()
            e.date=e.date.dt.strftime('%Y-%m-%d')
            signals=pd.DataFrame(sigs)
            for s in SYMS:
                mask=signals.symbol==s
                signals.loc[mask,'change']=data[s].Close.pct_change().loc[ref.index].values
            save(directory/f'{period}-{key}.json',dict(curve=records(e),trades=records(tr),
                 series={s:records(signals[signals.symbol==s]) for s in SYMS}))
            print('Verified local history',period,key,flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--private',action='store_true')
    export(p.parse_args().private)

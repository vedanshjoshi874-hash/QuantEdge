"""No market I/O. The CLI runs inside a throwaway synthetic repository."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

import holdout


def command(root,*args):
    return subprocess.run(args,cwd=root,capture_output=True,text=True,check=True).stdout.strip()


def test_synthetic_commands(tmp_path, monkeypatch):
    root=tmp_path
    for name in [*holdout.FILES,'results/research/manifest.sha256','.gitignore']:
        target=root/name
        target.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(holdout.ROOT/name,target)

    # No network provider is imported in this process or the download subprocess.
    (root/'fixture.py').write_text("""
import holdout
import pandas as pd
def synthetic(symbol,start,end):
    idx=pd.bdate_range(start,end,inclusive='left',name='Date')
    return pd.DataFrame(dict(Open=100.,High=101.,Low=99.,Close=100.,Volume=10.,
                        Dividends=0.,**{'Stock Splits':0.}),index=idx)
if __name__=='__main__':
    cfg=holdout.engine.STRATEGY
    for symbol in cfg['symbols']+[cfg['benchmark']]:
        synthetic(symbol,cfg['download_start'],'2026-01-01').to_csv('data/raw/'+holdout.filename(symbol))
""")
    (root/'data/raw').mkdir(parents=True)
    command(root,sys.executable,'fixture.py')
    (root/'yfinance.py').write_text("""
from fixture import synthetic
class Ticker:
    def __init__(self,symbol):
        self.symbol=symbol
    def history(self,start,end,**kwargs):
        assert end=='2026-12-25'
        f = synthetic(self.symbol, start, end)
        f.index = f.index.as_unit('s').tz_localize('Asia/Kolkata')
        return f
""")
    command(root,'git','init','-q')
    command(root,'git','add','.')
    command(root,'git','-c','user.name=Fixture','-c','user.email=fixture@example.invalid',
            'commit','-qm','Synthetic fixture')
    commit=command(root,'git','rev-parse','HEAD')
    def run(action,last="2026-12-24"):
        return command(root,sys.executable,'holdout.py',action,'--cutoff','2026-12-24',
                       '--last-session',last,'--approved','--frozen-commit',commit)
    before=holdout.digest(root/'data/raw/NSEI.csv')
    with pytest.raises(subprocess.CalledProcessError) as wrong_date:
        run('download','2026-12-23')
    assert 'Require frozen cutoff' in wrong_date.value.stderr
    dirty=root/'dirty.txt'
    dirty.touch()
    with pytest.raises(subprocess.CalledProcessError) as exc:
        run('download')
    assert 'clean tree' in exc.value.stderr
    dirty.unlink()
    assert run('download')=='download completed'
    assert holdout.digest(root/'data/raw/NSEI.csv')==before
    assert '2026-01-15' not in (root/'data/holdout/NSEI.csv').read_text()
    assert run('reconcile')=='reconcile completed'
    assert not (root/'results/holdout').exists()
    assert run('evaluate')=='evaluate completed'
    out=root/'results/holdout'
    assert holdout.completed(out)
    record=json.loads((out/'complete.json').read_text())
    assert record['commit']==commit and len(record['snapshot']['hashes'])==6
    assert record['last_session']=='2026-12-24'
    assert json.loads((out/'metrics.json').read_text())['net_return']==0
    monkeypatch.setattr(holdout,'SNAPSHOT',root/'data/holdout')
    with pytest.raises(FileExistsError):
        holdout.snapshot({},None,None)
    with pytest.raises(subprocess.CalledProcessError) as duplicate:
        run('evaluate')
    assert 'Already reserved' in duplicate.value.stderr
    assert holdout.completed(out)
    app=AppTest.from_file(str(root/'dashboard.py'),default_timeout=45).run()
    assert 'Final holdout' in app.radio[0].options
    app.radio[0].set_value('test').run()
    assert not app.exception and len(app.get('plotly_chart'))>=5
    (out/'metrics.json').write_text('{}')
    assert not holdout.completed(out)
    # An interrupted evaluation must never have a completion marker.
    failed=root/'failed'
    monkeypatch.setattr(holdout,'RESULT',failed)
    monkeypatch.setattr(holdout.engine,'ROOT',root)
    def interrupt(*args):
        raise RuntimeError('Injected failure')
    monkeypatch.setattr(holdout.engine,'simulate',interrupt)
    with pytest.raises(RuntimeError,match='Injected failure'):
        holdout.evaluate(holdout.engine.STRATEGY,'2026-12-24','2026-12-24',{'commit':commit})
    assert failed.is_dir() and not holdout.completed(failed)


def test_cutoff_and_revision(tmp_path,monkeypatch):
    f=pd.DataFrame(dict(Open=100.,High=101.,Low=99.,Close=100.,Volume=10.,
                        Dividends=0.,**{'Stock Splits':0.}),index=pd.to_datetime(['2025-12-31','2026-01-02']))
    with pytest.raises(ValueError,match='cutoff'):
        holdout.normalize(f,'2025-12-31','2026-01-01')
    cfg=dict(benchmark='B',download_start='2025-12-31',validation=['2025-12-31']*2)
    monkeypatch.setattr(holdout.engine,'load_prices',lambda *args:{'B':f.iloc[:1].assign(Volume=20.)})
    with pytest.raises(ValueError,match='historical revision'):
        holdout.check_history({'B':f},cfg,'2026-01-02')
    monkeypatch.setattr(holdout,'RESULT',tmp_path)
    assert not holdout.completed(tmp_path)
    with pytest.raises(FileExistsError):
        holdout.evaluate({},None,None,{})


def test_dashboard_without_local_files(tmp_path):
    target=tmp_path/'dashboard.py'
    shutil.copyfile(holdout.ROOT/'dashboard.py',target)
    folder=tmp_path/'results/research/volume/validation'
    folder.mkdir(parents=True)
    shutil.copyfile(holdout.ROOT/'results/research/volume/validation/metrics.json',folder/'metrics.json')
    app=AppTest.from_file(str(target),default_timeout=45).run()
    assert not app.exception and 'Local files' in app.info[0].value
    assert 'download_data.py' in app.code[0].value
    assert len(app.radio[0].options)==2


def test_checksum_mismatch(tmp_path,monkeypatch):
    monkeypatch.setattr(holdout,'MANIFEST',tmp_path/'hashes')
    monkeypatch.setattr(holdout,'ROOT',tmp_path)
    monkeypatch.setattr(holdout,'FILES',['config.json'])
    (tmp_path/'config.json').write_text('{}')
    (tmp_path/'hashes').write_text('invalid')
    monkeypatch.setattr(holdout,'git',lambda *args:'abc' if args[0]=='rev-parse' else '')
    with pytest.raises(ValueError,match='checksums'):
        holdout.verify_freeze('abc')


@pytest.mark.parametrize('change', ['none', 'date', 'missing', 'price', 'dividend'])
def test_history_precision_and_revisions(monkeypatch, change):
    dates = pd.date_range('2025-12-29', periods=3, name='Date', unit='us')
    old = pd.DataFrame(dict(Open=100., High=101., Low=99., Close=100., Volume=10.,
                            Dividends=0., **{'Stock Splits': 0.}), index=dates)
    cfg = dict(benchmark='B', download_start='2025-12-29',
               validation=['2025-01-01', '2025-12-31'])
    monkeypatch.setattr(holdout.engine, 'load_prices', lambda *args: {'B': old})
    fresh = old.copy()
    fresh.index = dates.as_unit('s').tz_localize('Asia/Kolkata')
    fresh = holdout.normalize(fresh, '2025-12-29', '2025-12-31')
    assert fresh.index.unit == 's' and old.index.unit == 'us'
    if change == 'none':
        holdout.check_history({'B': fresh}, cfg, '2025-12-31')
        return
    if change == 'date':
        fresh = fresh.rename(index={dates[0]: pd.Timestamp('2025-12-28')})
    elif change == 'missing':
        fresh = fresh.drop(dates[1])
    elif change == 'price':
        fresh.loc[dates[1], 'Close'] += 0.000001
    else:
        fresh.loc[dates[1], 'Dividends'] = 1.
    with pytest.raises(ValueError, match='historical revision'):
        holdout.check_history({'B': fresh}, cfg, '2025-12-31')

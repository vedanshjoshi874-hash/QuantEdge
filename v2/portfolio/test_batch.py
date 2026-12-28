import pandas as pd
import pytest
from .batch import WEIGHTS, SYMS, grid, simulate, target, START, COST


def days(n):
    dates = pd.bdate_range('2022-01-03', periods=n)
    bars = {s: {d: dict.fromkeys(WEIGHTS, 10-i) |
                dict(Open=100., Close=100., Low=99., Dividends=0., atr=2., regime='bull')
                for d in dates} for i,s in enumerate(SYMS)}
    return bars, dates


def test_grid():
    assert len(grid()) == 22
    bars, dates = days(1)
    day = {s: bars[s][dates[0]] for s in SYMS}
    def alloc(index):
        return [x[0] for x in target(day,grid()[index]).values()]
    assert alloc(0) == [.2,.2,0,0,0]
    assert alloc(10) == pytest.approx([.2,.2,.2,.12,.12])
    day[SYMS[0]]['regime'] = 'bear'
    assert sum(alloc(16)) == pytest.approx(.4)
    day[SYMS[-1]]['atr'] = 4
    assert alloc(18)[-1] < alloc(18)[-2]
    for bar in day.values():
        bar.update(dict.fromkeys(WEIGHTS,0))
    assert sum(alloc(0)) == 0


def test_next_open_fees_and_dividend():
    bars, dates = days(4)
    bars[SYMS[0]][dates[1]]['Dividends'] = 3
    bars[SYMS[0]][dates[2]]['Dividends'] = 2
    eq = simulate(bars, dates, grid()[0])
    assert eq.gross.tolist() == [0,39800,0,39800]
    assert eq.equity.iloc[-1] == pytest.approx(START+199*2-79600*COST)
    assert eq.cash.iloc[-1] == eq.equity.iloc[-1]


def test_gap_halt_and_prefix():
    bars, dates = days(16)
    prior = simulate(bars,dates,grid()[0])
    for s in SYMS:
        bars[s][dates[11]].update(Open=60., Low=58.)
    eq = simulate(bars,dates,grid()[0])
    pd.testing.assert_frame_equal(prior.iloc[:11],eq.iloc[:11])
    assert eq.halted.iloc[11:].all()
    assert eq.gross.iloc[11] == 398*60
    assert eq.gross.iloc[12:].sum() == 0


def test_schedule():
    bars, dates = days(25)
    for s in SYMS:
        for d in dates[2:]:
            bars[s][d].update(dict.fromkeys(WEIGHTS,-1))
    for index, exit_day in [(0,11),(1,22)]:
        eq = simulate(bars,dates,grid()[index])
        assert eq.gross.to_numpy().nonzero()[0].tolist()==[1,exit_day]


def test_saved_portfolio_batch():
    import json
    from .batch import RESULT, OUT, PERIODS, HERE, digest, select
    lock = json.loads((RESULT/'lock.json').read_text())
    assert digest(HERE/'batch.py') == lock['source']
    assert digest(RESULT/'development.csv') == lock['development']
    previous = pd.read_csv(OUT/'experiments.csv')
    for period in PERIODS:
        table = pd.read_csv(RESULT/(period+'.csv'), index_col='id')
        assert list(table.index) == ['V1','B07','Nifty','Basket']+[x['id'] for x in grid()]
        annual = table.filter(regex='^20[0-9]{2}$')
        assert ((1+annual).prod(axis=1)-1-table.net).abs().max() < 1e-10
        assert table.invested.between(0,1).all()
        assert (table.fees >= 0).all()
        if period == 'development':
            assert select(table)[1] == lock['selected']
        for key in ['V1','B07']:
            old = previous[(previous.window==period)&(previous.id==key)].iloc[0]
            for metric in ['net','dd','sharpe','invested']:
                assert table.at[key,metric] == pytest.approx(old[metric],abs=1e-8)
            assert table.at['Nifty','net'] == pytest.approx(old.nifty)
            assert table.at['Basket','net'] == pytest.approx(old.basket)

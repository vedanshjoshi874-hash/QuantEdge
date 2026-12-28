"""Read-only UX checks. No market downloads or simulation calls."""
from pathlib import Path
import shutil

import pandas as pd
import streamlit as st
import pytest
from streamlit.testing.v1 import AppTest

import terminal_data as db

ROOT = Path(__file__).resolve().parents[1]


def app():
    view = AppTest.from_file(str(ROOT/"terminal.py"), default_timeout=90).run()
    assert not view.exception
    return view


def visit(view, index):
    view.button(key=f"nav{index}").click().run()
    assert not view.exception
    assert view.session_state["qe_page"] == index


def test_public_terminal(monkeypatch):
    monkeypatch.setenv("QUANTEDGE_PUBLIC","1")
    view = app()
    for period in db.WINDOWS:
        view.selectbox(key="window").set_value(period).run()
        assert not view.exception
        assert len(view.get("plotly_chart")) == 4
        levels,daily = db.levels(period)
        assert not daily
        m = db.metrics(period)
        for col,field in zip(db.PORTS,["net_return","benchmark_return","equal_weight_return"]):
            assert levels[col].iloc[-1] == pytest.approx(100000*(1+m[field]))
        assert db.private(period,"signals").empty
        assert db.candles(period,"LT.NS","2025-01-01").empty
    for index in range(1,8):
        visit(view,index)
        if index in (1,2,6):
            assert any("public release" in x.value for x in view.markdown)
        if index == 3:
            view.number_input[3].set_value(600.).run()
            assert not view.exception and view.warning
        if index == 5:
            assert len(view.dataframe) >= 2
        if index == 7:
            assert view.code[0].value == db.FROZEN


def test_local_terminal(monkeypatch):
    monkeypatch.delenv("QUANTEDGE_PUBLIC",raising=False)
    if not all((db.folder("test")/name).exists() for name in ("signals.csv","trades.csv","equity.csv")):
        pytest.skip("Local private holdout records unavailable")
    view=app()
    assert len(view.get("plotly_chart")) == 4
    visit(view,1)
    assert len(view.dataframe[0].value)==5
    view.selectbox[0].select_index(5).run()
    assert not view.exception
    day=view.session_state["asof_test"]
    visit(view,2)
    assert view.session_state["asof_test"]==day
    assert len(view.get("plotly_chart"))>=2
    visit(view,6)
    assert len(view.dataframe[0].value)==db.metrics("test")["trade_count"]
    view.text_input[0].set_value("no such company").run()
    assert not view.exception and view.info


def test_size_limits():
    assert db.size(100000,50000,100,2,.002)==pytest.approx((199,96,19939.8,199*4.392,"Allocation cap"))
    assert db.size(100000,50000,100,3,.002)[0]==156
    assert db.size(100000,100,100,2,.002)[0]==0
    assert db.size(100000,50000,100,50,.002) is None


def test_decision_semantics():
    m=db.metrics("test")
    for decision,explanation in [("SELL","existing long"),("HOLD","Retain"),
                                  ("BUY","New long"),("STAY OUT","No position")]:
        score={"BUY":35,"SELL":-5}.get(decision,12)
        row=pd.Series(dict(decision=decision,score=score,**{k:score for k in db.NAMES}))
        assert explanation in db.explain(row,m)


def test_incomplete_and_corrupt_records(monkeypatch,tmp_path):
    dest=tmp_path/"results/holdout"
    dest.mkdir(parents=True)
    shutil.copyfile(ROOT/"config.json",tmp_path/"config.json")
    for name in ("complete.json","metrics.json"):
        shutil.copyfile(db.folder("test")/name,dest/name)
    monkeypatch.setattr(db,"ROOT",tmp_path)
    (dest/"monthly.csv").write_text("date,equity,benchmark,equal_weight\n2026-01,0,0,0\n")
    assert db.levels("test")[0].empty
    assert db.metrics("test")["net_return"]<0
    (dest/"metrics.json").write_text("{}")
    assert not db.metrics("test")
    (dest/"complete.json").write_text("")
    assert not db.metadata()


def test_resilience_diagnostic():
    ab=db.diagnose("ablation")
    assert len(ab.columns)==3
    assert (ab.loc["without resilience"] < ab.loc["all five"]).all()
    assert db.diagnose("costs").loc[20,"test"]==pytest.approx(db.metrics("test")["net_return"])


@pytest.mark.parametrize("public", [True, False], ids=["month-end", "daily"])
def test_plotted_endpoints(monkeypatch, public):
    monkeypatch.setenv("QUANTEDGE_PUBLIC", "1" if public else "0")
    if not public and not all((db.folder(p)/"equity.csv").is_file() for p in db.WINDOWS):
        pytest.skip("Daily curves require the local equity ledgers")
    curves = []
    original = st.plotly_chart

    def capture(figure, *args, **kwargs):
        if all(t.type == "scatter" for t in figure.data) and [t.name for t in figure.data] == list(db.PORTS.values()):
            curves.append(figure)
        return original(figure, *args, **kwargs)

    monkeypatch.setattr(st, "plotly_chart", capture)
    view = app()
    for period in db.WINDOWS:
        curves.clear()
        view.selectbox(key="window").set_value(period).run()
        assert not view.exception and len(curves) == 1
        assert db.levels(period)[1] == (not public)
        metrics = db.metrics(period)
        for trace, field in zip(curves[0].data, ("net_return", "benchmark_return", "equal_weight_return")):
            expected = db.CFG["initial_capital"] * (1 + metrics[field])
            assert round(float(trace.y[-1]), 2) == round(expected, 2), (period, trace.name)

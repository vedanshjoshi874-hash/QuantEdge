"""Saved output consistency checks, independent of private inputs."""
import json
from math import prod, isclose
from .research import ROOT, OUT, digest

REPORT = json.loads((ROOT.parent/'frontend/public/research.json').read_text())


def test_selection_lock():
    lock = json.loads((OUT/'lock.json').read_text())
    assert REPORT['lock'] == lock
    for name, expected in lock['source'].items():
        assert digest(ROOT/name) == expected


def test_period_compounding():
    assert len(REPORT['experiments']) == 31 * 3
    for row in REPORT['experiments']:
        ref = REPORT[row['window']]
        months = {x['month']: x['net'] for x in REPORT['monthly'] if x['id'] == row['id']}
        for metric, field in [('net', 'equity'), ('basket', 'equal_weight'), ('nifty', 'benchmark')]:
            values = [months[x['date']] if metric == 'net' else x[field] for x in ref]
            assert isclose(prod(1 + x for x in values) - 1, row[metric], abs_tol=1e-8), (row['id'], metric)


def test_aggregate_boundary():
    def check(value):
        if isinstance(value, dict):
            assert not {'Open','High','Low','Close','Volume','series','curve','qty','fill','price','basis'} & value.keys()
            for k, v in value.items():
                if k == 'trades':
                    assert isinstance(v, int)
                check(v)
        elif isinstance(value, list):
            for v in value:
                check(v)
    check(REPORT)

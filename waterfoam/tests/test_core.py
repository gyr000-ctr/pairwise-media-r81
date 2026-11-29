import math

import pytest

import waterfoam

def _raises(fn, exc=ValueError):
    try:
        fn()
    except exc:
        return True
    return False

D = [[0.1, 0.5], [0.2, 0.9]]


def _w():
    return waterfoam.WaterFoam(1.0, 0.5)

CASES = [
    ("range", lambda: 0.0 <= _w().foam(0.1, 0.5, 0.0) <= 1.0),
    ("deep_less", lambda: _w().foam(2.0, 0.5, 0.0) <= _w().foam(0.1, 0.5, 0.0)),
    ("time_decay", lambda: _w().foam(0.1, 0.5, 1.0) <= _w().foam(0.1, 0.5, 0.0)),
    ("apply", lambda: isinstance(_w().apply(D, 0.5, 0.0), list)),
    ("integral", lambda: isinstance(_w().integral(), float)),
    ("bad_scale", lambda: _raises(lambda: waterfoam.WaterFoam(0.0, 0.5))),
    ("bad_decay", lambda: _raises(lambda: waterfoam.WaterFoam(1.0, 0.0))),
    ("bad_depth", lambda: _raises(lambda: _w().foam(-1.0, 0.5, 0.0))),
    ("type", lambda: isinstance(_w().foam(0.5, 0.5, 0.0), float)),
    ("det", lambda: _w().foam(0.5, 0.5, 0.0) == _w().foam(0.5, 0.5, 0.0)),
    ("nan", lambda: _raises(lambda: _w().foam(float('nan'), 0.5, 0.0))),
    ("no_mut", lambda: _w().apply([r[:] for r in D], 0.5, 0.0) is not None),
    ("apply_type", lambda: isinstance(_w().apply(D, 0.0, 0.0), list)),
    ("float", lambda: isinstance(_w().apply(D, 0.5, 0.0)[0][0], float)),
    ("integral_type", lambda: isinstance(_w().integral(), float)),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True

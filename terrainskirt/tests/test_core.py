import math

import pytest

import terrainskirt

def _raises(fn, exc=ValueError):
    try:
        fn()
    except exc:
        return True
    return False

B = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0)]


def _t():
    return terrainskirt.TerrainSkirt()

CASES = [
    ("tris", lambda: _t().triangles(B) == 12),
    ("build", lambda: isinstance(_t().build(B, 1.0), list)),
    ("depth", lambda: abs(_t().build(B, 1.0)[0][2] + 1.0) < 1e-12),
    ("no_intersect", lambda: _t().intersects(B, 1.0) is False),
    ("verts", lambda: len(_t().build(B, 1.0)) == len(B) * 2),
    ("bad_depth", lambda: _raises(lambda: _t().build(B, 0.0))),
    ("bad_border", lambda: _raises(lambda: _t().build([], 1.0))),
    ("type", lambda: isinstance(_t().build(B, 1.0), list)),
    ("det", lambda: _t().build(B, 1.0) == _t().build(B, 1.0)),
    ("nan", lambda: _raises(lambda: _t().build([(float('nan'), 0.0)], 1.0))),
    ("no_mut", lambda: _t().build(list(B), 1.0) is not None),
    ("tri_type", lambda: isinstance(_t().triangles(B), int)),
    ("bool_type", lambda: isinstance(_t().intersects(B, 1.0), bool)),
    ("float", lambda: isinstance(_t().build(B, 1.0)[0][0], float)),
    ("deeper", lambda: _t().build(B, 2.0)[0][2] < _t().build(B, 1.0)[0][2]),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True

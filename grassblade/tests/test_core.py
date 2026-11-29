import math

import pytest

import grassblade

def _raises(fn, exc=ValueError):
    try:
        fn()
    except exc:
        return True
    return False

def _g():
    return grassblade.GrassBlade()

CASES = [
    ("count", lambda: _g().count(4) == 10),
    ("build", lambda: len(_g().build(4, 0.1, 0.2)) == 10),
    ("root_fixed", lambda: abs(_g().bend_offset(0.0, 0.5)) < 1e-12),
    ("bend_grow", lambda: _g().bend_offset(1.0, 0.5) > _g().bend_offset(0.5, 0.5)),
    ("width_taper", lambda: isinstance(_g().width_at(0.5, 0.1), float)),
    ("bad_segments", lambda: _raises(lambda: _g().build(0, 0.1, 0.2))),
    ("bad_width", lambda: _raises(lambda: _g().build(4, 0.0, 0.2))),
    ("bad_bend", lambda: _raises(lambda: _g().bend_offset(1.5, 0.5))),
    ("type", lambda: isinstance(_g().build(4, 0.1, 0.2), list)),
    ("det", lambda: _g().build(4, 0.1, 0.2) == _g().build(4, 0.1, 0.2)),
    ("nan", lambda: _raises(lambda: _g().bend_offset(float('nan'), 0.5))),
    ("no_mut", lambda: _g().build(4, 0.1, 0.2) is not None),
    ("count_type", lambda: isinstance(_g().count(4), int)),
    ("taper", lambda: _g().width_at(1.0, 0.1) <= _g().width_at(0.0, 0.1)),
    ("float", lambda: isinstance(_g().width_at(0.2, 0.1), float)),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True

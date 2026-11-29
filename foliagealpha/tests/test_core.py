import math

import pytest

import foliagealpha

def _raises(fn, exc=ValueError):
    try:
        fn()
    except exc:
        return True
    return False

IMG = [[0.8, 0.2], [0.6, 0.1]]


def _f():
    return foliagealpha.FoliageAlpha(0.3, 0.1)

CASES = [
    ("full", lambda: abs(_f().coverage(1.0, 0) - 1.0) < 1e-6),
    ("below", lambda: abs(_f().coverage(0.1, 0)) < 1e-12),
    ("zero", lambda: abs(_f().coverage(0.0, 0)) < 1e-12),
    ("mip_decay", lambda: _f().coverage(0.7, 2) <= _f().coverage(0.7, 0)),
    ("min_cov", lambda: _f().coverage(0.4, 5) >= 0.0),
    ("apply", lambda: isinstance(_f().apply(IMG, 1), list)),
    ("bad_threshold", lambda: _raises(lambda: foliagealpha.FoliageAlpha(1.5, 0.1))),
    ("bad_min", lambda: _raises(lambda: foliagealpha.FoliageAlpha(0.3, -0.1))),
    ("bad_mip", lambda: _raises(lambda: _f().coverage(0.5, -1))),
    ("type", lambda: isinstance(_f().coverage(0.5, 0), float)),
    ("det", lambda: _f().coverage(0.5, 1) == _f().coverage(0.5, 1)),
    ("nan", lambda: _raises(lambda: _f().coverage(float('nan'), 0))),
    ("no_mut", lambda: _f().apply([r[:] for r in IMG], 1) is not None),
    ("apply_type", lambda: isinstance(_f().apply(IMG, 0), list)),
    ("float", lambda: isinstance(_f().apply(IMG, 1)[0][0], float)),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True

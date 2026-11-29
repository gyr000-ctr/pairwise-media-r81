import math

import pytest

import sundisc

def _raises(fn, exc=ValueError):
    try:
        fn()
    except exc:
        return True
    return False

def _s():
    return sundisc.SunDisc(0.5, 0.6)

CASES = [
    ("radius", lambda: _s().radius() > 0.0),
    ("center", lambda: abs(_s().intensity(0.0) - 1.0) < 1e-6),
    ("outside", lambda: abs(_s().intensity(2.0)) < 1e-12),
    ("limb", lambda: _s().intensity(0.9) < _s().intensity(0.1)),
    ("edge", lambda: _s().intensity(1.0) < 0.6),
    ("bad_angular", lambda: _raises(lambda: sundisc.SunDisc(0.0, 0.6))),
    ("bad_darkening", lambda: _raises(lambda: sundisc.SunDisc(0.5, 1.5))),
    ("bad_r", lambda: _raises(lambda: _s().intensity(-0.1))),
    ("type", lambda: isinstance(_s().intensity(0.3), float)),
    ("det", lambda: _s().intensity(0.3) == _s().intensity(0.3)),
    ("nan", lambda: _raises(lambda: _s().intensity(float('nan')))),
    ("no_mut", lambda: _s().intensity(0.5) is not None),
    ("radius_type", lambda: isinstance(_s().radius(), float)),
    ("angular", lambda: _s().angular_deg() == 0.5),
    ("float", lambda: isinstance(_s().radius(), float)),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True

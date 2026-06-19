"""Unit tests for ccd. Run: python -m pytest ccd/test_ccd.py -q  (or python ccd/test_ccd.py)."""
import numpy as np
from ccd.core import causal_direction, score, DEFAULT_CONFOUND_THRESHOLD


def _rng(seed=0):
    return np.random.default_rng(seed)


def test_many_to_one_forward():
    # y = x^2 is many-to-one: x->y should be detected on most seeds.
    hits = 0
    for seed in range(10):
        r = _rng(seed)
        x = r.standard_normal(2000)
        y = x ** 2 + 0.3 * r.standard_normal(2000)
        if causal_direction(x, y).direction == "x->y":
            hits += 1
    assert hits >= 7, f"expected >=7/10 x->y, got {hits}"


def test_antisymmetry():
    # swapping arguments should flip the sign of the score.
    r = _rng(1)
    x = r.standard_normal(1500)
    y = np.sin(2 * x) + 0.4 * r.standard_normal(1500)
    s_xy = score(x, y)
    s_yx = score(y, x)
    assert np.sign(s_xy) == -np.sign(s_yx), (s_xy, s_yx)
    assert abs(s_xy + s_yx) < 1e-9, "score must be exactly antisymmetric"


def test_confounded_has_lower_confidence_than_direct():
    # Phase 4's validated claim is DISTRIBUTIONAL: hidden common cause X<-Z->Y yields a
    # systematically smaller |s| than direct X->Y. Test the median shift, not per-pair.
    direct, confounded = [], []
    for seed in range(20):
        r = _rng(200 + seed)
        z = r.standard_normal(2000)
        x = z ** 2 + 0.5 * r.standard_normal(2000)
        y = np.exp(0.5 * np.clip(z, -3, 3)) + 0.3 * r.standard_normal(2000)
        confounded.append(causal_direction(x, y).confidence)
        r2 = _rng(900 + seed)
        a = r2.standard_normal(2000)
        b = a ** 2 + 0.3 * r2.standard_normal(2000)
        direct.append(causal_direction(a, b).confidence)
    assert np.median(direct) > np.median(confounded), \
        f"direct median |s| {np.median(direct):.4f} should exceed confounded {np.median(confounded):.4f}"


def test_length_mismatch_raises():
    try:
        score(np.zeros(10), np.zeros(11))
    except ValueError:
        return
    raise AssertionError("expected ValueError on length mismatch")


def test_constant_input_is_safe():
    # degenerate constant column must not crash; score is finite.
    r = _rng(3)
    x = r.standard_normal(500)
    y = np.zeros(500)
    s = score(x, y)
    assert np.isfinite(s)


if __name__ == "__main__":
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in fns:
        fn()
        print(f"ok  {fn.__name__}")
    print(f"\n{len(fns)} tests passed")

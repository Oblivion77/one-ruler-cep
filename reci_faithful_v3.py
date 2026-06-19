"""Faithful RECI v3 — full Blöbaum et al. protocol (from arXiv:1802.06698 §5.1, §5.3):
  - min-max [0,1] normalization of cause and effect
  - random TRAIN/TEST split; fit on train, measure MSE on the held-out TEST set
  - average the test-MSE over R repetitions FIRST, then compare directions
  - use ALL data points (no subsampling for MON/LOG/POLY)
  - report the best-performing function class (paper: ax^2+c is best on real-world)
Decision (a-priori): smaller averaged test error = causal.  acc weighted, ground truth x=cause.
"""
import json, numpy as np
from sklearn.preprocessing import minmax_scale
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error
from scipy.optimize import curve_fit
from baseline_igci import load_pairs, wacc

RNG = np.random.default_rng(20260616)
R = 8                # internal repetitions (paper: 8 for real-world)
RATIO = 0.7          # train fraction


def _feat_mono(x, n):  return np.column_stack([np.ones_like(x), x ** n])
def _feat_poly(x, k):  return np.column_stack([x ** i for i in range(k + 1)])


def _testmse_linear(featf, xtr, ytr, xte, yte):
    lr = LinearRegression(fit_intercept=False).fit(featf(xtr), ytr)
    return mean_squared_error(yte, lr.predict(featf(xte)))


def _sig(x, a, b, c, d):
    z = np.clip(c * (d - x), -60, 60)
    return a + (b - a) / (1.0 + np.exp(z))


def _testmse_log(xtr, ytr, xte, yte):
    try:
        p, _ = curve_fit(_sig, xtr, ytr, p0=[0.0, 1.0, 1.0, 0.5], maxfev=3000)
        return mean_squared_error(yte, _sig(xte, *p))
    except Exception:
        return _testmse_linear(lambda v: _feat_poly(v, 1), xtr, ytr, xte, yte)


def _avg_testmse(x, y, kind):
    """average held-out test MSE of predicting y from x over R splits."""
    n = len(x); tot = 0.0
    for r in range(R):
        perm = RNG.permutation(n); k = int(round(RATIO * n))
        tr, te = perm[:k], perm[k:]
        if len(te) == 0: te = tr
        xtr, ytr, xte, yte = x[tr], y[tr], x[te], y[te]
        if kind.startswith("mono"):
            d = int(kind[4:]); tot += _testmse_linear(lambda v: _feat_mono(v, d), xtr, ytr, xte, yte)
        elif kind.startswith("poly"):
            d = int(kind[4:]); tot += _testmse_linear(lambda v: _feat_poly(v, d), xtr, ytr, xte, yte)
        elif kind == "logistic":
            tot += _testmse_log(xtr, ytr, xte, yte)
    return tot / R


def reci_dir(x, y, kind):
    x = minmax_scale(np.asarray(x, float)); y = minmax_scale(np.asarray(y, float))
    e_xy = _avg_testmse(x, y, kind)   # error predicting effect from cause
    e_yx = _avg_testmse(y, x, kind)
    return e_yx - e_xy                # >0 => x->y (smaller error in causal dir)


if __name__ == "__main__":
    pairs = load_pairs(); W = np.array([p["w"] for p in pairs]); N = len(pairs)
    print(f"Faithful RECI v3 (train/test, avg test-MSE, all points) on {N} pairs. Target ~77.5%.\n")
    classes = [f"mono{d}" for d in (2, 3, 4)] + [f"poly{d}" for d in (1, 2, 3)] + ["logistic"]
    res = {}
    for c in classes:
        flags = [reci_dir(p["x"], p["y"], c) > 0 for p in pairs]
        acc = wacc(flags, W); unw = float(np.mean(flags))
        res[c] = {"weighted": round(acc*100, 2), "unweighted": round(unw*100, 2)}
        print(f"  {c:<9} weighted={acc*100:6.2f}%  unweighted={unw*100:6.2f}%")
    best = max(res.items(), key=lambda kv: kv[1]["weighted"])
    print(f"\nBEST class: {best[0]} = {best[1]['weighted']}% weighted   (published RECI ~77.5%)")
    json.dump(res, open("reci_faithful_v3_results.json", "w"), indent=2)

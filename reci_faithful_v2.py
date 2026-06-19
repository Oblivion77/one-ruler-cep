"""Faithful RECI reproduction (Blöbaum et al. AISTATS 2018), mirroring the Causal Discovery
Toolbox reference: min-max [0,1] rescaling + polynomial regression + MSE comparison.
Goal: reproduce the published ~77.5% on Tübingen and explain my earlier ~55% failure.

Variants tested:
  cdt3       : CDT default exactly — PolynomialFeatures(deg 3), zero the linear+quadratic cols
  polyD      : plain polynomial of degree D (const+x+...+x^D), no zeroing  (sweep D)
  monoD      : pure monomial  y ~ const + x^D                              (sweep D)
  logistic   : RECI with a logistic/sigmoid fit (paper's other reported regressor)
Decision (a-priori): smaller regression error = causal.  score = MSE(b->a) - MSE(a->b) > 0 => a->b.
"""
import json
import numpy as np
from sklearn.preprocessing import minmax_scale, PolynomialFeatures
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error
from scipy.optimize import curve_fit
from baseline_igci import load_pairs, _cap, wacc


def _poly_feat(x, degree, zero12):
    P = PolynomialFeatures(degree=degree)
    px = P.fit_transform(x.reshape(-1, 1))
    if zero12 and px.shape[1] > 2:
        px[:, 1] = 0.0; px[:, 2] = 0.0   # CDT quirk: drop linear & quadratic terms
    return px


def _fit_mse_poly(xin, yt, degree, zero12):
    px = _poly_feat(xin, degree, zero12)
    lr = LinearRegression().fit(px, yt)
    return mean_squared_error(yt, lr.predict(px))


def _mono_feat(x, degree):
    return np.column_stack([np.ones_like(x), x ** degree])


def _fit_mse_mono(xin, yt, degree):
    F = _mono_feat(xin, degree)
    lr = LinearRegression().fit(F, yt)
    return mean_squared_error(yt, lr.predict(F))


def _sigmoid(x, a, b, c, d):
    return a / (1.0 + np.exp(-b * (x - c))) + d


def _fit_mse_logistic(xin, yt):
    try:
        p, _ = curve_fit(_sigmoid, xin, yt, p0=[1.0, 1.0, 0.5, 0.0], maxfev=4000)
        return mean_squared_error(yt, _sigmoid(xin, *p))
    except Exception:
        # fall back to linear if the sigmoid won't converge
        return _fit_mse_poly(xin, yt, 1, False)


def reci_score(x, y, kind="cdt3"):
    a = minmax_scale(np.asarray(x, float))
    b = minmax_scale(np.asarray(y, float))
    if kind == "cdt3":
        return _fit_mse_poly(b, a, 3, True) - _fit_mse_poly(a, b, 3, True)
    if kind.startswith("poly"):
        d = int(kind[4:]); return _fit_mse_poly(b, a, d, False) - _fit_mse_poly(a, b, d, False)
    if kind.startswith("mono"):
        d = int(kind[4:]); return _fit_mse_mono(b, a, d) - _fit_mse_mono(a, b, d)
    if kind == "logistic":
        return _fit_mse_logistic(b, a) - _fit_mse_logistic(a, b)
    raise ValueError(kind)


if __name__ == "__main__":
    pairs = load_pairs()
    N = len(pairs); W = np.array([p["w"] for p in pairs])
    XY = [_cap(p["x"], p["y"]) for p in pairs]
    print(f"RECI faithful reproduction on {N} Tübingen pairs (weighted). Published target ~77.5%.\n")
    variants = ["cdt3"] + [f"poly{d}" for d in (2, 3, 4, 5, 6, 9)] + \
               [f"mono{d}" for d in (2, 3, 4, 5)] + ["logistic"]
    results = {}
    for v in variants:
        flags = []
        for x, y in XY:
            try:
                s = reci_score(x, y, v)
            except Exception:
                s = 0.0
            flags.append(s > 0)            # ground truth: x is the cause
        acc = wacc(flags, W)
        unw = float(np.mean(flags))
        results[v] = {"weighted": round(acc * 100, 2), "unweighted": round(unw * 100, 2)}
        print(f"  {v:<10} weighted={acc*100:6.2f}%   unweighted={unw*100:6.2f}%")
    json.dump(results, open("reci_faithful_v2_results.json", "w"), indent=2)
    best = max(results.items(), key=lambda kv: kv[1]["weighted"])
    print(f"\nbest: {best[0]} = {best[1]['weighted']}% (published RECI ~77.5%)")

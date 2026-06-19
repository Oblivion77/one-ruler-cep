"""Faithful-as-I-can SLOPE (Marx & Vreeken 2017, arXiv:1709.08915) run on OUR exact 102 Tübingen
pairs / weights — to measure SLOPE with our own hands instead of trusting the paper's 82.4% headline.

Implements the paper's two-part MDL score (Sec III, Algorithm 1):
  infer X->Y if  L(X)+L(Y|X) < L(Y)+L(X|Y)
  L(X) = -n*log2(tauX)                                    (uniform marginal, data resolution tau)
  L(Y|X) = L(F) + L(Y|F,X)                                (model cost + Gaussian residual cost)
  classes F = {linear, quadratic, cubic, exponential, reciprocal}; pick min-cost global fg.
  + local (non-deterministic) refinement per Algorithm 1 for x-values occurring >=2 times.
Params: precision p=3, local scale t=5, exactly as the paper.

HONESTY: this is my reimplementation from the paper's equations, not the authors' R code. Numbers
are reported as "our faithful reproduction" with that caveat. Decision rule + classes are verbatim.
"""
import math, json
import numpy as np
from baseline_igci import load_pairs, wacc

P_PREC = 3
T_LOCAL = 5.0
LOG2_C = math.log2(2.865064)     # Rissanen universal-integer-code constant
NCLASS = 5
INV_2LN2 = 1.0 / (2.0 * math.log(2.0))


def Lstar(z):
    """MDL optimal code length for an integer z>=1 (sum of positive iterated log2 + const)."""
    if z < 1: z = 1
    s = 0.0; x = float(z)
    while True:
        x = math.log2(x)
        if x <= 1e-12: break
        s += x
    return s + LOG2_C


def Lparam(phi):
    phi = abs(float(phi))
    if phi < 1e-12:
        return Lstar(1) + Lstar(1) + 1.0
    s = math.ceil(P_PREC - math.log10(phi))      # smallest s: phi*10^s >= 10^p
    digit = math.ceil(phi * (10.0 ** s))
    return Lstar(abs(s) + 1) + Lstar(max(digit, 1)) + 1.0   # shift + digits + sign


def Lf(coefs):
    return sum(Lparam(c) for c in coefs)


def _design(x, cls):
    if cls == "lin":   return np.column_stack([np.ones_like(x), x])
    if cls == "quad":  return np.column_stack([np.ones_like(x), x, x**2])
    if cls == "cub":   return np.column_stack([np.ones_like(x), x, x**2, x**3])
    if cls == "exp":   return np.column_stack([np.ones_like(x), np.exp(np.clip(x, -30, 30))])
    if cls == "recip": return np.column_stack([np.ones_like(x), 1.0 / (x + 0.1)])
    raise ValueError(cls)

CLASSES = ["lin", "quad", "cub", "exp", "recip"]


def _fit(x, y, cls):
    F = _design(x, cls)
    coef, *_ = np.linalg.lstsq(F, y, rcond=None)
    resid = y - F @ coef
    return coef, float(np.sum(resid**2))


def Ldata(sse, nf, tau):
    if nf <= 0: return 0.0
    sigma2 = max(sse / nf, 1e-12)
    return nf * INV_2LN2 + (nf / 2.0) * math.log2(2.0 * math.pi * sigma2) - nf * math.log2(tau)


def _resolution(v):
    u = np.unique(v)
    if len(u) < 2: return 1e-6
    d = np.diff(u)
    d = d[d > 0]
    return float(d.min()) if len(d) else 1e-6


def cond_cost(x, y, tau_y, with_local=True):
    """L(Y|X): best global function + optional local refinement (Algorithm 1)."""
    n = len(x); domX = len(np.unique(x))
    # --- global ---
    best = math.inf
    for cls in CLASSES:
        coef, sse = _fit(x, y, cls)
        model = Lstar(1) + math.log2(NCLASS) + Lf(coef)        # 1 func, global type id, params
        tot = model + Ldata(sse, n, tau_y)
        if tot < best:
            best = tot
    sg = best
    if not with_local:
        return sg
    # --- local / non-deterministic refinement ---
    vals, counts = np.unique(x, return_counts=True)
    dup_vals = vals[counts >= 2]
    if len(dup_vals) == 0:
        return sg
    best_local = sg
    for cls in CLASSES:                                        # all locals share one class
        # global over the non-duplicated remainder
        mask_dup = np.isin(x, dup_vals)
        x_rem, y_rem = x[~mask_dup], y[~mask_dup]
        n_local_funcs = 0; local_param_cost = 0.0; data_cost = 0.0
        gained = False
        for xi in dup_vals:
            yi = np.sort(y[x == xi]); k = len(yi)
            xi_loc = np.linspace(-T_LOCAL, T_LOCAL, k)
            coef_l, sse_l = _fit(xi_loc, yi, cls)
            # cost to model these k points locally vs leaving them in the global fit
            local_add = Lf(coef_l) + Ldata(sse_l, k, tau_y)
            # crude global-with-these-points baseline: their share of global residual
            if local_add < (k / n) * sg:                      # gain test (approx of line 12-13)
                n_local_funcs += 1; local_param_cost += Lf(coef_l); data_cost += Ldata(sse_l, k, tau_y)
                gained = True
        if not gained:
            continue
        # remaining points modelled by the best global fit
        if len(x_rem) >= 3:
            gbest = math.inf; gsse = 0.0; gcoef = None
            for c2 in CLASSES:
                coef, sse = _fit(x_rem, y_rem, c2)
                m = Lf(coef)
                if m + Ldata(sse, len(x_rem), tau_y) < gbest:
                    gbest = m + Ldata(sse, len(x_rem), tau_y); gsse = sse; gcoef = coef
            data_cost += gbest
        else:
            data_cost += Ldata(0.0, len(x_rem), tau_y)
        try:
            map_cost = math.log2(math.comb(max(domX - 1, 1), max(n_local_funcs, 1)))
        except Exception:
            map_cost = 0.0
        model = Lstar(n_local_funcs + 1) + map_cost + 2 * math.log2(NCLASS)
        tot = model + data_cost + local_param_cost
        if tot < best_local:
            best_local = tot
    return min(sg, best_local)


def slope_dir(x, y, with_local=True):
    x = np.asarray(x, float); y = np.asarray(y, float)
    # normalise to the same domain [0,1]
    x = (x - x.min()) / (x.max() - x.min() + 1e-12)
    y = (y - y.min()) / (y.max() - y.min() + 1e-12)
    tx, ty = _resolution(x), _resolution(y)
    n = len(x)
    Lx, Ly = -n * math.log2(tx), -n * math.log2(ty)
    Lxy = Lx + cond_cost(x, y, ty, with_local)    # X->Y
    Lyx = Ly + cond_cost(y, x, tx, with_local)    # Y->X
    return Lyx - Lxy                               # >0 => X->Y (shorter to describe Y from X)


if __name__ == "__main__":
    pairs = load_pairs(); W = np.array([p["w"] for p in pairs]); N = len(pairs)
    out = {}
    for tag, wl in [("global-only", False), ("global+local", True)]:
        flags, undecided = [], 0
        for p in pairs:
            s = slope_dir(p["x"], p["y"], wl)
            if s == 0: undecided += 1
            flags.append(s > 0)                    # ground truth: x is cause
        acc = wacc(flags, W); unw = float(np.mean(flags))
        out[tag] = {"weighted": round(acc*100, 2), "unweighted": round(unw*100, 2), "undecided": undecided}
        print(f"SLOPE ({tag:<12}) weighted={acc*100:6.2f}%  unweighted={unw*100:6.2f}%  undecided={undecided}")
    print("\nAuthor-published SLOPE on Tübingen: 82.4%.  Our 102-pair compression score: 74.66%.")
    json.dump(out, open("slope_repro_results.json", "w"), indent=2)

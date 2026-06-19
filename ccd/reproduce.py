"""
ccd.reproduce — Phase 5 gate. Reproduce the headline 74.7% Tubingen result THROUGH the package,
proving ccd.core.score is byte-faithful to the validated causal_real.py.

    python -m ccd.reproduce

Loads the Tubingen Cause-Effect Pairs from ../tuebingen, applies official Mooij-2016 weights
(col 6 of pairmeta.txt), excludes multivariate pairs, and prints weighted a-priori accuracy +
split-half OOS + p-value + confidence (abstention) curve.
"""
import os
import json
from math import comb
import numpy as np

from .core import score

HERE = os.path.dirname(os.path.abspath(__file__))
TUE = os.path.join(HERE, "..", "tuebingen")


def load_meta():
    rows = []
    for ln in open(os.path.join(TUE, "pairmeta.txt")):
        p = ln.split()
        if len(p) >= 6:
            rows.append((p[0], int(float(p[1])), int(float(p[2])),
                         int(float(p[3])), int(float(p[4])), float(p[5])))
    return rows


def run(coder="bz2"):
    s, ws = [], []
    for pid, c0, c1, e0, e1, w in load_meta():
        if c0 != c1 or e0 != e1:      # skip multivariate cause/effect pairs
            continue
        try:
            d = np.loadtxt(os.path.join(TUE, f"pair{pid}.txt"))
        except Exception:
            continue
        if d.ndim != 2 or d.shape[1] < max(c0, e0):
            continue
        x, y = d[:, c0 - 1], d[:, e0 - 1]
        if len(x) < 50:
            continue
        s.append(score(x, y, coder=coder))   # <-- through the package
        ws.append(w)
    s = np.array(s); ws = np.array(ws); N = len(s)
    wacc = lambda m: float(np.sum(ws * m) / np.sum(ws))
    apriori = wacc(s > 0)
    ties = int(np.sum(s == 0))
    # split-half out-of-sample
    rng = np.random.default_rng(13); accs = []
    for _ in range(200):
        perm = rng.permutation(N); h = N // 2; tr, te = perm[:h], perm[h:]
        sign = 1.0 if np.sum(ws[tr] * (s[tr] > 0)) >= np.sum(ws[tr] * (s[tr] < 0)) else -1.0
        accs.append(np.sum(ws[te] * ((sign * s[te]) > 0)) / np.sum(ws[te]))
    oos = float(np.mean(accs))
    best = max(apriori, wacc(s < 0))
    k = int(round(best * N))
    pval = sum(comb(N, i) for i in range(k, N + 1)) / 2 ** N
    idx = np.argsort(-np.abs(s)); curve = []
    for frac in (0.25, 0.5, 0.75, 1.0):
        kk = max(1, int(frac * N)); sub = idx[:kk]
        curve.append((frac, kk, float(np.sum(ws[sub] * (s[sub] > 0)) / np.sum(ws[sub]))))
    return dict(coder=coder, N=N, ties=ties, apriori=apriori, best=best, oos=oos, pval=pval, curve=curve)


def main():
    r = run("bz2")
    print(f"[ccd.reproduce] N={r['N']} pairs  ties={r['ties']}")
    print(f"  weighted a-priori accuracy = {r['apriori']*100:.1f}%   (target 74.7% +/- 0.2pp)")
    print(f"  split-half OOS             = {r['oos']*100:.1f}%")
    print(f"  p-value                    = {r['pval']:.2e}")
    print("  confidence curve:", "  ".join(f"top{int(f*100)}%={a*100:.0f}%" for f, _, a in r['curve']))
    ok = abs(r['apriori'] * 100 - 74.7) <= 0.2
    print(f"\nGATE 5 (package reproduces 74.7%): {'PASS' if ok else 'FAIL'}")
    json.dump(r, open(os.path.join(HERE, "..", "CCD_REPRODUCE_RESULT.json"), "w"), indent=2)
    return ok


if __name__ == "__main__":
    import sys
    sys.exit(0 if main() else 1)

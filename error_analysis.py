"""
Deep-dive error analysis of the 25% miss on Tubingen, using the canonical ccd.score.
For every 1->1 pair: recompute s, predicted direction, truth, margin |s|, n.
Then characterize WHICH pairs we miss and WHY.
"""
import json, os
import numpy as np
from ccd.core import score

HERE = os.path.dirname(__file__)
TDIR = os.path.join(HERE, "tuebingen")

def load_meta():
    meta = {}
    for line in open(os.path.join(TDIR, "pairmeta.txt")):
        p = line.split()
        if len(p) < 6:
            continue
        pid, cs, ce, es, ee, w = p[0], int(p[1]), int(p[2]), int(p[3]), int(p[4]), float(p[5])
        meta[pid] = dict(cs=cs, ce=ce, es=es, ee=ee, w=w)
    return meta

def load_pair(pid):
    arr = np.loadtxt(os.path.join(TDIR, f"pair{pid}.txt"))
    return arr

rows = []
meta = load_meta()
for pid, m in meta.items():
    # only univariate 1->1
    if not (m["cs"] == m["ce"] and m["es"] == m["ee"]):
        continue
    arr = load_pair(pid)
    if arr.ndim != 2 or arr.shape[1] < 2:
        continue
    col_cause = m["cs"] - 1
    col_effect = m["es"] - 1
    cause = arr[:, col_cause]
    effect = arr[:, col_effect]
    # Always feed (x=col0, y=col1) to score; truth tells us which is cause.
    x = arr[:, 0]; y = arr[:, 1]
    s = score(x, y)               # s>0 => x(col0) is cause
    pred_x_is_cause = s > 0
    truth_x_is_cause = (col_cause == 0)
    correct = (pred_x_is_cause == truth_x_is_cause)
    rows.append(dict(pid=pid, s=float(s), margin=abs(float(s)),
                     correct=bool(correct), w=m["w"], n=int(arr.shape[0]),
                     truth="x->y" if truth_x_is_cause else "y->x"))

rows.sort(key=lambda r: r["margin"])
n = len(rows)
unw = np.mean([r["correct"] for r in rows])
wsum = sum(r["w"] for r in rows)
wacc = sum(r["w"] for r in rows if r["correct"]) / wsum
print(f"N={n}  unweighted={unw:.4f}  weighted={wacc:.4f}")

wrong = [r for r in rows if not r["correct"]]
right = [r for r in rows if r["correct"]]
print(f"wrong={len(wrong)}  right={len(right)}")

mw = np.array([r["margin"] for r in wrong])
mr = np.array([r["margin"] for r in right])
print(f"\nmargin |s|: WRONG  median={np.median(mw):.4f}  mean={mw.mean():.4f}  p25={np.percentile(mw,25):.4f} p75={np.percentile(mw,75):.4f}")
print(f"margin |s|: RIGHT  median={np.median(mr):.4f}  mean={mr.mean():.4f}  p25={np.percentile(mr,25):.4f} p75={np.percentile(mr,75):.4f}")

# Abstain sweep: if we drop the lowest-margin pairs, does accuracy on the rest rise?
print("\nABSTAIN SWEEP (drop pairs with |s| < thr):")
for thr in [0.0, 0.005, 0.01, 0.02, 0.03, 0.05, 0.08, 0.12]:
    kept = [r for r in rows if r["margin"] >= thr]
    if not kept:
        continue
    acc = np.mean([r["correct"] for r in kept])
    cov = len(kept) / n
    print(f"  thr={thr:.3f}  coverage={cov:5.1%} ({len(kept):3d})  acc={acc:.4f}")

# Length relationship
print("\nLENGTH (n samples): correct vs wrong")
nr = np.array([r["n"] for r in right]); nw = np.array([r["n"] for r in wrong])
print(f"  RIGHT median n={np.median(nr):.0f}   WRONG median n={np.median(nw):.0f}")

# The confidently-wrong pairs (high margin, wrong) — these are the real failures
print("\nCONFIDENTLY WRONG (|s|>=0.05, but wrong) — the genuine failures:")
for r in sorted(wrong, key=lambda r:-r["margin"]):
    if r["margin"] >= 0.05:
        print(f"  pair{r['pid']}  s={r['s']:+.4f}  truth={r['truth']}  n={r['n']}  w={r['w']}")

print("\nALL WRONG pairs (sorted by margin):")
for r in sorted(wrong, key=lambda r:r["margin"]):
    print(f"  pair{r['pid']}  s={r['s']:+.4f}  |s|={r['margin']:.4f}  truth={r['truth']}  n={r['n']}")

json.dump(rows, open(os.path.join(HERE, "error_analysis_rows.json"), "w"), indent=1)
print("\nwrote error_analysis_rows.json")

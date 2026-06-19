"""IGCI baseline head-to-head vs sorted-conditional compression on Tubingen.
Pre-registered in PREREG_BASELINE_IGCI.md. Ties counted INCORRECT. Weighted by Tubingen w.
IGCI: slope (integral) estimator, Gaussian (primary) + uniform (secondary) reference measure.
Decision f = C_xy - C_yx, f<0 => x->y.  Ground truth: x = cause.
"""
import os, json
import numpy as np
from ccd.reproduce import load_meta
from ccd.core import score, DEFAULT_MAXLEN

HERE = os.path.dirname(os.path.abspath(__file__))
TUE = os.path.join(HERE, "tuebingen")


def _cap(x, y, maxlen=DEFAULT_MAXLEN):
    if len(x) > maxlen:
        idx = np.linspace(0, len(x) - 1, maxlen).astype(int)
        return x[idx], y[idx]
    return x, y


def _C(a, b):
    """mean log|db/da| after sorting by a; skip ties in either coordinate."""
    idx = np.argsort(a, kind="mergesort")
    a = a[idx]; b = b[idx]
    da = np.diff(a); db = np.diff(b)
    m = (da != 0) & (db != 0)
    if not np.any(m):
        return 0.0
    return float(np.mean(np.log(np.abs(db[m] / da[m]))))


def igci(x, y, ref="gaussian"):
    x = np.asarray(x, float); y = np.asarray(y, float)
    if ref == "uniform":
        x = (x - x.min()) / (x.max() - x.min() + 1e-12)
        y = (y - y.min()) / (y.max() - y.min() + 1e-12)
    else:  # gaussian
        x = (x - x.mean()) / (x.std() + 1e-12)
        y = (y - y.mean()) / (y.std() + 1e-12)
    return _C(x, y) - _C(y, x)  # f<0 => x->y


def load_pairs(min_n=50):
    out = []
    for pid, c0, c1, e0, e1, w in load_meta():
        if c0 != c1 or e0 != e1:
            continue
        try:
            d = np.loadtxt(os.path.join(TUE, f"pair{pid}.txt"))
        except Exception:
            continue
        if d.ndim != 2 or d.shape[1] < max(c0, e0):
            continue
        x, y = d[:, c0 - 1].astype(float), d[:, e0 - 1].astype(float)
        if len(x) < min_n:
            continue
        out.append({"pid": pid, "x": x, "y": y, "w": float(w), "n": len(x)})
    return out


def wacc(correct_flags, weights):
    correct_flags = np.array(correct_flags, float); weights = np.array(weights, float)
    return float(np.sum(weights * correct_flags) / np.sum(weights))


if __name__ == "__main__":
    pairs = load_pairs()
    rows = []
    for p in pairs:
        x, y = _cap(p["x"], p["y"])
        s = score(x, y)                          # s>0 => x->y (compression)
        fg = igci(x, y, "gaussian")              # f<0 => x->y
        fu = igci(x, y, "uniform")
        rows.append({"pid": p["pid"], "w": p["w"], "n": p["n"], "s": float(s),
                     "f_g": float(fg), "f_u": float(fu),
                     "comp_correct": s > 0,
                     "igci_g_correct": fg < 0,
                     "igci_u_correct": fu < 0,
                     "comp_dir": "x->y" if s > 0 else "y->x",
                     "igci_g_dir": "x->y" if fg < 0 else "y->x"})

    from scipy.stats import spearmanr
    W = sum(r["w"] for r in rows)
    comp_acc = wacc([r["comp_correct"] for r in rows], [r["w"] for r in rows])
    igci_g_acc = wacc([r["igci_g_correct"] for r in rows], [r["w"] for r in rows])
    igci_u_acc = wacc([r["igci_u_correct"] for r in rows], [r["w"] for r in rows])

    def head_to_head(ref):
        fkey = "f_g" if ref == "gaussian" else "f_u"
        ckey = "igci_g_correct" if ref == "gaussian" else "igci_u_correct"
        dkey = "igci_g_dir" if ref == "gaussian" else "igci_u_dir"
        for r in rows:
            r[dkey] = "x->y" if r[fkey] < 0 else "y->x"
        agree = [r for r in rows if r["comp_dir"] == r[dkey]]
        disagree = [r for r in rows if r["comp_dir"] != r[dkey]]
        agree_rate = sum(r["w"] for r in agree) / W
        dis_W = sum(r["w"] for r in disagree) if disagree else 0.0
        comp_wins = (sum(r["w"] for r in disagree if r["comp_correct"]) / dis_W) if dis_W else None
        agree_acc = (sum(r["w"] for r in agree if r["comp_correct"]) / sum(r["w"] for r in agree)) if agree else None
        rho = float(spearmanr([r["s"] for r in rows], [-r[fkey] for r in rows]).correlation)
        sabs = np.array([abs(r["s"]) for r in rows]); fabs = np.array([abs(r[fkey]) for r in rows])
        sz = (sabs - sabs.mean()) / (sabs.std() + 1e-12)
        fz = (fabs - fabs.mean()) / (fabs.std() + 1e-12)
        oc = [r["comp_correct"] if sz[i] >= fz[i] else r[ckey] for i, r in enumerate(rows)]
        oracle = wacc(oc, [r["w"] for r in rows])
        return {"ref": ref, "agree_rate_pct": round(agree_rate*100, 2),
                "n_disagree": len(disagree), "acc_when_agree_pct": round(agree_acc*100, 2),
                "comp_wins_disagreements_pct": round(comp_wins*100, 1) if comp_wins is not None else None,
                "signed_rank_corr": round(rho, 3), "oracle_combiner_pct": round(oracle*100, 2)}

    h_g = head_to_head("gaussian"); h_u = head_to_head("uniform")

    print(f"N={len(rows)}  (weighted)")
    print(f"  compression a-priori : {comp_acc*100:.2f}%")
    print(f"  IGCI gaussian (prereg primary): {igci_g_acc*100:.2f}%")
    print(f"  IGCI uniform  (secondary)     : {igci_u_acc*100:.2f}%")
    for h in (h_g, h_u):
        print(f"  -- vs IGCI {h['ref']}: agree {h['agree_rate_pct']}% | acc@agree {h['acc_when_agree_pct']}% | "
              f"disagree {h['n_disagree']}, comp wins {h['comp_wins_disagreements_pct']}% | "
              f"rho {h['signed_rank_corr']} | oracle {h['oracle_combiner_pct']}%")

    result = {
        "N": len(rows), "weighted": True,
        "compression_apriori_pct": round(comp_acc*100, 2),
        "igci_gaussian_apriori_pct": round(igci_g_acc*100, 2),
        "igci_uniform_apriori_pct": round(igci_u_acc*100, 2),
        "vs_gaussian": h_g, "vs_uniform": h_u,
        "estimator": "slope (integral); entropy-estimator variant NOT run",
        "prereg": "PREREG_BASELINE_IGCI.md",
    }
    json.dump(result, open("baseline_igci_results.json", "w"), indent=2)
    print("\nSaved baseline_igci_results.json")

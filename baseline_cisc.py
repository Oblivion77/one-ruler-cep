"""CISC — Causal Inference by Stochastic Complexity (Budhathoki & Vreeken 2017, arXiv:1702.06776)
run on the IDENTICAL Tubingen pairs / weighting / tie-convention as our compression score, so the
comparison is same-subset (not a cross-paper number).

CISC is defined for DISCRETE data. Tubingen pairs are continuous, so — as the discrete-MDL
literature does — we discretize each variable into equal-frequency bins. The number of bins is a
required choice with no canonical value for continuous inputs, so we sweep K and report the range
(this is stated honestly; CISC was not designed for continuous pairs and this is the standard
adaptation, not a tuned advantage for us).

Score: faithful multinomial NML stochastic complexity
    SC(X) = -Sum_k n_k ln(n_k/n)        (data / ML code length, in nats)
            + ln C_K^n                  (parametric complexity / regret)
with C_K^n the multinomial NML normalizing term via the Kontkanen-Myllymaki (2007) linear-time
recurrence  C_{k+1}^n = C_k^n + (n/(k-1)) C_{k-1}^n,  C_1^n = 1.
Conditional:  SC(Y|X) = Sum over x-bins of SC(Y restricted to that x-bin).
Decision (a-priori, no fitting):  infer X->Y  iff  SC(X)+SC(Y|X) < SC(Y)+SC(X|Y).  Ties => incorrect.
"""
import os, json
import numpy as np
from baseline_igci import load_pairs, _cap, wacc


def log_comp_multinomial(n: int, K: int) -> float:
    """ln of the multinomial NML normalizing constant C_K^n (Kontkanen-Myllymaki 2007)."""
    if n == 0 or K <= 1:
        return 0.0
    # C_2^n = Sum_{r=0}^{n} binom(n,r) (r/n)^r ((n-r)/n)^(n-r), via log-sum-exp for stability
    r = np.arange(0, n + 1)
    from scipy.special import gammaln
    logn = np.log(n)
    lt = gammaln(n + 1) - gammaln(r + 1) - gammaln(n - r + 1)
    with np.errstate(divide="ignore", invalid="ignore"):
        term_r = np.where(r > 0, r * (np.log(np.where(r > 0, r, 1)) - logn), 0.0)
        term_nr = np.where(n - r > 0, (n - r) * (np.log(np.where(n - r > 0, n - r, 1)) - logn), 0.0)
    lt = lt + term_r + term_nr
    m = lt.max()
    C2 = float(np.exp(m) * np.exp(lt - m).sum())
    if K == 2:
        return np.log(C2)
    Ckm1, Ck = 1.0, C2                    # C_1, C_2
    for k in range(2, K):                 # build C_3 .. C_K
        Ckm1, Ck = Ck, Ck + (n / (k - 1)) * Ckm1
    return float(np.log(Ck))


def stoch_complexity(labels: np.ndarray, K: int) -> float:
    n = len(labels)
    if n == 0:
        return 0.0
    counts = np.bincount(labels, minlength=K)
    nz = counts[counts > 0]
    data_cost = -float(np.sum(nz * np.log(nz / n)))
    return data_cost + log_comp_multinomial(n, K)


def cond_complexity(cond_lab: np.ndarray, tgt_lab: np.ndarray, Kc: int, Kt: int) -> float:
    total = 0.0
    for b in range(Kc):
        sel = cond_lab == b
        if sel.any():
            total += stoch_complexity(tgt_lab[sel], Kt)
    return total


def discretize_eqfreq(v: np.ndarray, K: int) -> np.ndarray:
    """equal-frequency (quantile) binning -> integer labels in [0,K)."""
    n = len(v)
    ranks = np.argsort(np.argsort(v, kind="mergesort"), kind="mergesort")
    lab = (ranks * K // n).astype(int)
    lab[lab >= K] = K - 1
    return lab


def cisc_direction(x, y, K):
    xl = discretize_eqfreq(np.asarray(x, float), K)
    yl = discretize_eqfreq(np.asarray(y, float), K)
    s_xy = stoch_complexity(xl, K) + cond_complexity(xl, yl, K, K)   # X->Y
    s_yx = stoch_complexity(yl, K) + cond_complexity(yl, xl, K, K)   # Y->X
    return s_xy, s_yx   # infer X->Y iff s_xy < s_yx


if __name__ == "__main__":
    pairs = load_pairs()
    Ks = [2, 3, 5, 8, 12]
    out = {"N": len(pairs), "weighted": True, "tie_convention": "incorrect",
           "discretization": "equal-frequency", "by_K": {}}
    print(f"CISC on {len(pairs)} Tubingen pairs (weighted, same subset as compression 74.7%)")
    for K in Ks:
        flags, ws = [], []
        for p in pairs:
            x, y = _cap(p["x"], p["y"])
            s_xy, s_yx = cisc_direction(x, y, K)
            flags.append(s_xy < s_yx)          # ground truth: x is cause
            ws.append(p["w"])
        acc = wacc(flags, ws)
        out["by_K"][K] = round(acc * 100, 2)
        print(f"  K={K:>2} bins : {acc*100:.2f}%")
    best = max(out["by_K"].values()); worst = min(out["by_K"].values())
    out["range_pct"] = [worst, best]
    print(f"  range over K: {worst:.1f}-{best:.1f}%   (compression baseline: 74.66%)")
    json.dump(out, open("baseline_cisc_results.json", "w"), indent=2)
    print("saved baseline_cisc_results.json")

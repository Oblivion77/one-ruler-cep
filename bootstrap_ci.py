"""Bootstrap 95% CI on the Tubingen weighted accuracy.
Pre-registered prediction: 95% CI ~66-83%, lower bound >50%.
"""
import os, json
import numpy as np
from ccd.reproduce import load_meta
from ccd.core import score

HERE = os.path.dirname(os.path.abspath(__file__))
TUE = os.path.join(HERE, "tuebingen")

# Load all pairs
pairs = []
for pid, c0, c1, e0, e1, w in load_meta():
    if c0 != c1 or e0 != e1:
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
    s = score(x, y)
    pairs.append({"s": float(s), "w": w, "correct": s > 0})

N = len(pairs)
ss = np.array([p["s"] for p in pairs])
ws = np.array([p["w"] for p in pairs])

# Point estimate
apriori = float(np.sum(ws * (ss > 0)) / np.sum(ws))
print(f"Point estimate: {apriori*100:.3f}% (N={N})")

# Bootstrap
rng = np.random.default_rng(42)
boot_accs = []
for _ in range(1000):
    idx = rng.integers(0, N, size=N)
    bs, bw = ss[idx], ws[idx]
    boot_accs.append(float(np.sum(bw * (bs > 0)) / np.sum(bw)))

boot_accs = np.array(boot_accs)
ci_lo, ci_hi = np.percentile(boot_accs, [2.5, 97.5])
ci_lo2, ci_hi2 = np.percentile(boot_accs, [5, 95])

print(f"Bootstrap 95% CI: [{ci_lo*100:.1f}%, {ci_hi*100:.1f}%]")
print(f"Bootstrap 90% CI: [{ci_lo2*100:.1f}%, {ci_hi2*100:.1f}%]")
print(f"Bootstrap mean: {boot_accs.mean()*100:.3f}%")
print(f"Bootstrap std: {boot_accs.std()*100:.2f}pp")
print(f"Lower bound above 50%: {ci_lo > 0.5}")

# Pre-registered verdict
pred_holds = (ci_lo * 100 >= 66) and (ci_hi * 100 <= 83) and (ci_lo > 0.5)
print(f"Pre-registered prediction (CI ~66-83%, lower>50%): {'HOLDS' if pred_holds else 'PARTIAL/FAILS'}")
print(f"  Predicted: 66-83%  Actual: {ci_lo*100:.1f}-{ci_hi*100:.1f}%")

output = {
    "N": N,
    "apriori_pct": round(apriori * 100, 3),
    "bootstrap_n": 1000,
    "seed": 42,
    "ci_95_lo_pct": round(ci_lo * 100, 2),
    "ci_95_hi_pct": round(ci_hi * 100, 2),
    "ci_90_lo_pct": round(ci_lo2 * 100, 2),
    "ci_90_hi_pct": round(ci_hi2 * 100, 2),
    "boot_mean_pct": round(boot_accs.mean() * 100, 3),
    "boot_std_pp": round(boot_accs.std() * 100, 3),
    "lower_above_chance": bool(ci_lo > 0.5),
    "prediction_registered": "95% CI ~66-83%, lower bound >50%",
    "prediction_holds": bool(pred_holds)
}
json.dump(output, open("bootstrap_ci.json", "w"), indent=2)

import shutil
shutil.copy("bootstrap_ci.json", "/home/patrick/hedgeclawd/data/causal/bootstrap_ci.json")
print("Saved bootstrap_ci.json")

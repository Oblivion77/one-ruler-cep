# Phase 4 Pre-Registration — Confounding Detector
*Written 2026-06-15T02:13 CEST — BEFORE any code is run*

## The idea (novel, not in existing literature)

Our score `s = C(X|sortY)/C(X) − C(Y|sortX)/C(Y)` detects causal direction by measuring
asymmetry. The hypothesis is that **hidden common cause** structures produce a DIFFERENT
signature: near-zero |s|, because NEITHER direction "wins."

**Reasoning:**

For X→Y (direct):
- s is large positive (X is identifiable cause, mechanism creates sorting-smoothness asymmetry)

For X←Z→Y (common cause, no direct link):
- X and Y are CORRELATED (both driven by Z) but neither causes the other
- Sorting X by Y makes X smoother only to the extent Z is shared — similar to sorting by X itself
- Sorting Y by X: same story
- Both sort-conditional compressions benefit equally → s ≈ 0 (no winner)
- The method is expected to abstain (|s| small) rather than pick a wrong direction

**Pre-registered pass condition (must be met before claiming success):**

1. **Separation condition:** median(|s|) for confounded pairs < median(|s|) for direct pairs.
   Specifically, we expect confounded |s| to be concentrated near 0, direct |s| to be spread
   and larger. A Mann-Whitney U test should show the distributions differ (p < 0.05).

2. **Top-quartile purity:** Among pairs ranked by |s| (high = confident direct), the top 25%
   should be >65% direct pairs (baseline would be 50%).

3. **Abstention curve for confounding:** Among pairs ranked by |s| low→high (the opposite of
   causal confidence), the bottom 25% by |s| should contain >60% confounded pairs.

**Pre-registered FAIL conditions (honest early stop):**

- If median(|s|_confounded) ≥ median(|s|_direct): no separation → method cannot detect confounding
- If Mann-Whitney p ≥ 0.05: distributions not significantly different → null result, report plainly
- If direction accuracy on confounded pairs > 55%: method is picking a spurious direction on
  confounded pairs, which would be a bug (should be ~50% on pairs where neither direction is true)

## Experimental design

**Dataset:**
- N=500 pairs of each type (direct causal, confounded), 2000 samples each pair
- RNG seed=99 (pre-registered, not tuned)

**Direct causal pairs (X→Y):** 5 function families × 100 pairs each
  - Polynomial: Y = a·X² + b·X + ε  (a,b ~ U[-2,2], ε ~ N(0,0.5))
  - Exponential: Y = exp(c·X) + ε  (c ~ U[0.5,2])
  - Sinusoidal: Y = sin(d·X) + ε  (d ~ U[1,3])
  - Linear+noise: Y = e·X + ε  (e ~ U[0.5,3], ε ~ N(0,1))
  - Cubic: Y = X³ + ε  (ε ~ N(0,0.5))

**Confounded pairs (X←Z→Y, no direct link):** 5 function families × 100 pairs each
  - Z~N(0,1), X = f₁(Z) + ε₁, Y = f₂(Z) + ε₂  (same families, different params)
  - Both X and Y are independently caused by Z, share only Z-driven correlation
  - ε₁, ε₂ are independent (no residual link)

**Score computation:** standard bz2 sorted-conditional (locked parameters from Phase 1 pre-reg:
  quantization levels=256, maxlen=8000, compressor=bz2)

## What "novel" means here

No published compression-based method (Origo, Ergo, CISC, NCD) has tested whether |s|~0
distinguishes confounding from causal direction. If our separation holds, it's a genuine
new diagnostic capability: a compressor can not only say WHO causes WHO, but flag WHEN
neither might be causing the other.

*Signed 2026-06-15T02:13 CEST — pre-registered before code is run*

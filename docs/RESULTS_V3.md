# V3 Extended-Robustness Results

Run 2026-06-15. Pre-registered in `PREREG_TESTS_V3.md` (predictions frozen before running).
Artifact: `test_v3_results.json`. Script: `test_v3_robustness.py`. bz2 / 256 levels. Ties counted INCORRECT.

## Test 1 — Controlled small-n subsampling  ⭐ FLAGSHIP — a number that hurts
Same 74 Tübingen pairs (full n ≥ 300, **median n = 878**) scored at **76.66%** full-length, then
randomly thinned to a fixed n:

| n_sub | 30 | 50 | 75 | 100 | 150 | 250 | full (≈878) |
|-------|----|----|----|-----|-----|-----|------|
| w-acc | **50.3%** | 57.6% | 55.5% | 55.4% | 55.5% | 60.7% | 76.7% |
| ties  | 1.5% | 1.4% | 1.0% | 0.7% | 1.0% | 0.4% | — |

**Verdict on prediction:** PARTIAL. Direction holds (small n hurts), but magnitude is *worse* than
predicted: n=30 hit literal chance (50.3%, predicted 55–63%) and the middle is a flat ~55% plateau,
not a clean monotone climb. Tie-rate stays <1.5% → small-n failure is confident **sign-noise**, not
honest abstention. The method needs many hundreds–thousands of points.

**Decision impact (matters for the live page + HedgeClawd screen):** the equity confounding screen
runs at **n=30–138** — exactly the band where this method is near chance on benchmark data. The
"0/11 confounded" equity result must be read as a *soft flag*, not a verdict, and the page's
"sweet spot 100–500 points → 80%" framing is **misleading**: that 80% was *which pairs* happened to
be that length (selection), not a tolerance for small samples. Controlled thinning refutes it.

## Test 2 — Noise robustness — prediction HOLDS
Symmetric Gaussian measurement noise on both variables, v' = v + k·std(v)·ε:

| k     | 0 | 0.10 | 0.25 | 0.50 | 1.0 | 2.0 |
|-------|---|------|------|------|-----|-----|
| w-acc | 74.66% | 68.94% | 67.74% | 63.51% | 53.57% | 50.72% |

Clean monotone decline to chance at k=2. Even **10% noise costs ~6pp**. Honest: noise-sensitive.

## Test 3 — Monotone-transform invariance — SURPRISE, mechanism insight
Both variables transformed before scoring (all preserve the copula / rank-coupling):

| condition   | identity | rank (uniform marginal) | gaussianize (normal marginal) |
|-------------|----------|-------------------------|-------------------------------|
| w-acc       | 74.66%   | **58.72%** (−16pp)      | 73.48% (preserved)            |

Both transforms keep the copula, yet **rank collapses and Gaussian survives**. So the signal is
**NOT purely copula-based** — it lives in the interaction between the marginal distribution's *shape*
and the quantization grid. A flat (uniform) marginal makes the quantized deltas too regular and kills
the asymmetry; a curved (Gaussian) marginal preserves it. This is closer to IGCI-style marginal
exploitation than the clean "copula" story, and it is consistent with the bijective-falsification
failure (grid × shape interaction is doing real work). **Practical caveat: do not rank-normalize
inputs before scoring.** Prediction was split (predicted both ≥68%; only Gaussian held) — informative miss.

## Test 4 — Per-bin reliability — prediction FAILS (non-monotone)
102 pairs binned into |s| quintiles:

| quintile (mean \|s\|) | Q1 (0.007) | Q2 (0.025) | Q3 (0.054) | Q4 (0.19) | Q5 (5.34) |
|---------------------|-----------|-----------|-----------|----------|----------|
| w-acc               | 65.3%     | **27.7%** | 82.2%     | 86.9%    | 87.0%    |

High confidence (Q3–Q5, |s|≳0.05) is reliably ~85%. But there is a sub-chance **danger band** at
Q2 (|s|≈0.02–0.05, just above the 0.02 abstain threshold) where calls are *worse than a coin-flip*.
So |s| is a usable confidence signal **only in its upper range**; near the threshold it is noise.
The cumulative top-quarter claim (88.9%) remains true and is unaffected, but the blanket
"more confident ⇒ more often right" is **not monotone** and is softened on the page.

---
### Net
Two findings strengthen the method's honest characterization (noise curve clean; high-|s|
calibration excellent). Three force honest caveats now propagated to PAPER.md and the live page:
small-n ≈ chance (flagship), rank-normalization fragility, and a near-threshold danger band.

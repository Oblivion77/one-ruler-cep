# Can we push 74.7% toward SoTA? — pre-registered results (PREREG_BOOST.md)

Ran 5 principled variants on the identical 102 Tübingen pairs. Pre-registered the predictions and
the decision rule (point > baseline AND paired-bootstrap ΔCI excludes 0 AND both split-halves agree)
*before* running. **Honest verdict: none cleared the bar.** The mid-70s is a real ceiling for tweaks
to this construction.

| variant | acc | Δ vs 74.66 | paired-boot ΔCI (pp) | split-half (ev/od) | real gain? |
|---|---|---|---|---|---|
| baseline (bz2) | 74.7% | — | — | — | — |
| E2 dither+avg | 76.3% | +1.6 | [−8.0, +11.1] | +5.7 / −2.4 | **no** |
| E1 multi-compressor | 75.5% | +0.9 | [−6.6, +8.1] | +7.4 / −5.6 | **no** |
| E3a detrend MA-7 | 75.6% | +0.9 | [−12.5, +14.0] | +13.3 / −11.2 | **no** |
| E4 ens comp+IGCI | 75.6% | +1.0 | [−8.9, +10.9] | +6.6 / −4.5 | **no** |
| E5 ens comp+IGCI+RECI | 74.8% | +0.2 | [−9.3, +9.9] | +2.8 / −2.4 | **no** |
| E3b detrend binned-16 | 73.7% | −0.9 | [−10.1, +7.9] | — | no (hurt) |
| RECI alone (weak reimpl.) | 62.3% | −12.3 | — | — | n/a |
| IGCI-uniform alone | 66.1% | −8.6 | — | — | n/a |

## What this means (honest)

1. **Every variant's gain is within noise.** The best raw numbers (dither 76.3%, detrend/ensemble
   ~75.6%) look like improvements but: their paired-bootstrap Δ confidence intervals all **straddle
   zero**, and all **flip sign across the two halves** (up on evens, down on odds). That is the
   fingerprint of luck, not signal — exactly what the pre-registered guard exists to reject. Had we
   kept "the best of 5" we'd have falsely claimed +1.6pp.

2. **The benchmark is too small to resolve sub-~5pp gains.** With 102 pairs the bootstrap Δ-CIs are
   ±8–14pp wide. So even a *genuine* 2pp tweak could not be proven here. The realistic route to a
   *provable* improvement is therefore NOT tweaking — it's a fundamentally stronger signal.

3. **The detrend idea (E3) — importing SLOPE/RECI's functional modeling — did not break through.**
   Removing a smooth trend before compressing the residual was the highest-hope idea; it nudged
   +0.9pp (MA) and −0.9pp (binned), both noise. The marginal-shape signal our method relies on and
   the residual-functional signal don't simply add.

4. **Caveat on the ensembles:** my quick RECI reimplementation scores only 62% here (vs its
   published 77.5%) — a weak nonparametric version, same fidelity problem as the CISC attempt. So
   "ensembling didn't help" is **not proven**; an ensemble with a *faithful* SLOPE/RECI is the one
   route left untested, and it remains the most plausible way to reach ~80%.

## Follow-up: faithful-RECI ensemble attempt (reci_boost.py)
Tried to rescue the ensemble by replacing the toy binned-mean RECI with a proper RBF kernel-ridge
RECI. It still scored only **54.9%** (vs published 77.5%) — a *second* failed faithful reimplementation
after CISC (~35%). The ensembles built on it (comp+RECI 71.2%, comp+IGCI+RECI 69.6%) all *hurt*.
Conclusion: I cannot faithfully reproduce RECI/SLOPE in a quick pass (consistently ~20pp below
published), so the ensemble route **cannot be fairly judged without the authors' own code** — that's
a tooling task, not a result. Note: the only ensemble where *both* components are faithfully
computable (compression + IGCI) was E4 = 75.6%, already within noise of baseline.

## Bottom line
The honest answer to "can we get from mid-70s to SoTA by improving our method?" is: **not with these
principled tweaks, and not provably on a 102-pair benchmark.** SLOPE's 82% comes from genuinely
different machinery (fitted regression description lengths), not a knob on ours. The defensible
position stays: best-in-class among compression methods, competitive with model-based ones, and we
did *not* manufacture a higher number by fishing. Untested upside: a faithful SLOPE/RECI ensemble.

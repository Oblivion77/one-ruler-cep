# Phase 3 — Mechanism Understanding
*Written 2026-06-15T01:43 — based on bijective falsification test result (PHASE3_BIJECTIVE_RESULT.json)*

## The central finding: a dual mechanism

The bijective falsification test revealed that sorted-conditional bz2 does NOT collapse to
chance on all bijective functions. This forces us to be more precise about WHY the method works.

**The original (incomplete) story:** sorting by cause makes effect smooth because many-to-one
functions have a rough inverse; sorting by effect makes cause rough. This asymmetry is the
injectivity asymmetry.

**The complete (empirically grounded) story:** there are TWO separable mechanisms:

---

### Mechanism 1 — Injectivity asymmetry (the "rough inverse" signal)

For any function f where f⁻¹ is not a function (many-to-one: y=x², y=|x|, y=sin(x)):
- Sorting samples by X → Y values are smooth (f is locally monotone over the sorted X window)
- Sorting samples by Y → X values jump (multiple X map to same Y, so same Y-neighborhood
  contains X values from disjoint branches of f⁻¹)
- Delta-code of X|sorted(Y) is rougher → bz2 compresses it worse
- Signal s > 0 correctly identifies X as cause

This is what we originally claimed. It's real and drives the strong performance on:
- Non-bijective synthetic (quadratic/abs/sin: 100% correct)
- Tübingen pairs with strong functional dependence (top quartile: ~89%)
- SIM-c, SIM-ln, SIM-G (62-68%)

---

### Mechanism 2 — Marginal distribution asymmetry (the "IGCI-like" signal)

For ANY causal direction X→Y=f(X), the OUTPUT distribution p(Y) is shaped by BOTH:
- The shape of f (how it transforms probability mass)
- The input distribution p(X)

If f is bijective but nonlinear, the Jacobian |df/dx| is non-constant, and p(Y) becomes
non-uniform even when p(X) is Gaussian. Example: y = x³ where x~N(0,1):
- p(Y) has heavier tails than p(X) (moments: E[Y²] = E[X⁶] >> E[X²])
- The δ-code of sorted Y covers a wider range with concentrated steps near 0
- The delta-code of sorted X is the "natural" bz2-compressible form of a Gaussian

The sorted-conditional score then detects this **marginal asymmetry**: C(X|sorted Y) is large
because sorting by Y re-orders X in an un-Gaussian way (X³ sorted by Y = X sorted by X³ =
X sorted by X, which is smooth — wait, let me recheck).

**Careful recheck of the cubic case at noise=0:**

For y = x³ (noise=0):
- Sorting X by Y: since y=x³ is monotone, sorting by Y IS the same as sorting by X.
  So C(X|sorted by Y) = C(sorted X) = SMALL (delta-coded ascending Gaussian is compact)
- Sorting Y by X: since y=x³ and X is sorted, Y = x³ sorted = also monotone.
  C(Y|sorted by X) = C(sorted Y) = ALSO SMALL (delta-coded ascending cubic of Gaussian)

But sorted Y (=x³ sorted) has larger deltas at the tails than sorted X. The ratio
C(X|sortY)/C(X) vs C(Y|sortX)/C(Y) compares relative compressibility improvement.

The delta-code of |sorted X| (uniform spacing of Gaussian quantiles) compresses very well.
The delta-code of |sorted Y=X³| has non-uniform spacing (larger near tails) → bz2 cannot
exploit uniform runs → C(Y|sortX) / C(Y) is SMALLER improvement than C(X|sortY)/C(X).

So s = C(X|sortY)/C(X) − C(Y|sortX)/C(Y) < 0 → method predicts Y is the cause!

This is confirmed by the data: cubic at noise=0 shows **0% X→Y correct** — the method
confidently says Y causes X. This is Mechanism 2 in a "wrong direction" form: the method
picks up that p(Y=x³) is "harder to compress efficiently under sort-conditioning" than p(X),
and interprets that as "Y is the cause."

**The IGCI connection:**

Information Geometric Causal Inference (Janzing et al. 2012, Schölkopf et al. 2012) proposes:
if X→Y, then the mechanism (f) and the cause (p(X)) are INDEPENDENT. This means:
- p(X) is "simple" (e.g., Gaussian, high entropy)
- p(Y) is "complex" (shaped by the composition of f with p(X))

For the reverse direction Y→X, if we were to posit that, the "mechanism" would need to
perfectly cancel the non-Gaussianity that f introduced — a coincidence. IGCI formalizes this
as: the causal direction has the simpler marginal.

**Our bz2 score implicitly implements an IGCI-like test:**
- C(X) = marginal compressibility of X
- C(Y) = marginal compressibility of Y
- The normalization C(X|sortY)/C(X) captures how much sorting by Y "helps" compress X
- A simpler (more Gaussian, more uniform) marginal gives a larger relative gain from sorting
- The method therefore favors predicting as "cause" the variable with the more Gaussian
  (bz2-friendly) marginal

**Key insight:** our sort-conditioning normalization is SIMULTANEOUSLY measuring:
1. Injectivity signal: how much rougher is f⁻¹ than f?
2. Marginal signal: how much simpler (more compressible) is p(X) than p(Y)?

---

### When each mechanism dominates

| Scenario | Mechanism 1 | Mechanism 2 | Net |
|----------|------------|------------|-----|
| y = x² + ε, Gaussian X | Strong (quadratic 2-to-1) | Moderate (p(Y) half-Gaussian) | Very high accuracy |
| y = x³ (pure, no noise) | Zero (bijective) | Strong (p(Y) heavier-tailed) | ~100% — BUT wrong direction! |
| y = x³ + ε, small noise | M1 appears (ε breaks bijectivity) + M2 | Both fire, M1 now correctly aligned | ~100%, correct direction |
| y = 2x+1 (linear, Gaussian X) | Zero (bijective) | Zero (Gaussian output) | ~50% (chance) ✓ |
| High-noise GP (Mooij SIM raw) | Weak (noise dominates function) | Variable | ~58% (near chance) |

---

### Why the pure bijective case gave WRONG direction for cubic

At noise=0 for y=x³:
- M1 = 0 (bijective, no injectivity signal)
- M2 fires: BUT it fires in the WRONG direction (Y=x³ is "harder" to sort-compress relative
  to its marginal than X; the ratio C(X|sortY)/C(X) is SMALLER than C(Y|sortX)/C(Y))

This is because for a bijective monotone function, sort-by-Y and sort-by-X produce the same
ordering. So both conditional terms are equally "good" — the difference then becomes purely a
function of which marginal is MORE non-Gaussian (harder to compress normalized).

The cubic function makes Y heavier-tailed: the compressor spends more bits on Y's tail swings
even after sorting. So C(Y|sortX)/C(Y) is a SMALLER ratio than C(X|sortY)/C(X), giving s<0
→ predicts Y causes X. The marginal asymmetry fires BACKWARDS for pure cubics.

**Adding small noise fixes this:** ε breaks bijectivity, M1 activates and correctly says X→Y
(the rough-inverse signal is strong), overwhelming M2.

---

### Updated mechanism framing for the paper

**Honest description of what the score measures:**

`s = C(X|sortY)/C(X) − C(Y|sortX)/C(Y)` is a compression-based score that combines:

1. **Residual roughness ratio** (Mechanism 1): how much does sort-by-cause vs sort-by-effect
   reduce the conditional delta-code length, relative to the unconditional marginal? This
   captures the injectivity signal.

2. **Marginal complexity ratio** (Mechanism 2, IGCI-like): the denominator C(X) vs C(Y) acts
   as a normalizer that implicitly compares marginal compressibility. Under the independence-
   of-mechanism-and-distribution assumption (Schölkopf et al.), p(X) (cause) is simpler
   than p(Y) (effect), making C(X) smaller and the ratio for X larger.

These two mechanisms are ALIGNED for the typical case (noisy nonlinear functions): both
favor X as the cause when X→Y. They can conflict for pathological bijective cases with no
noise, but in practice (Tübingen, SIM-c, SIM-ln, SIM-G) noise is always present and M1 wins.

---

### Why the SIM-raw suite is the weak regime (honest explanation)

SIM-raw uses GP-sampled functions with high noise variance (signal-to-noise ratio often < 1).
- M1 is weak: high noise makes the conditional delta-code nearly as rough for cause→effect as
  for effect→cause (noise dominates function smoothness)
- M2 is also weak: heavy noise Gaussianizes both marginals (by CLT-like mixing)
- Result: 58%, p~0.10, near chance

This is not a bug — it's an honest profile: the method is a low-noise/strong-function detector.
The abstention curve still monotone-rises (top 25% = 76-100%) in all SIM suites, meaning the
method's confidence IS calibrated even in the weak regime.

---

### Can we push past 80% on Tübingen? Honest assessment.

Tübingen pairs already above ~75% are the "easy" ones: nonlinear functions, moderate noise,
clear injectivity. The remaining ~25% likely includes:
- Near-bijective functions with small injectivity signal
- High-noise pairs where both mechanisms are weak
- Confounded pairs where the causal structure is ambiguous

Pushing to >80% would require:
1. A STRONGER compressor that better captures tail structure (zstd-ultra/PPM might add 2-4pp)
2. A 2nd-order code (capturing variance of δ-code, not just mean) — could add 3-5pp
3. BUT: we must not overfit to Tübingen. Pre-registration is closed (PHASE1_PREREG.md).
   Any tuning now would be post-hoc. The honest claim is 74.7% (locked).

**Decision: do NOT tune further for Tübingen.** The locked 74.7% is the honest number.
We can show what zstd/PPM WOULD give in a clearly-labelled "exploration" table in the paper,
but the headline stays 74.7%.

---

### Phase 3 gate verdict

**GATE 3 MECHANISM: CONDITIONAL PASS with updated framing.**
- Bijective test: not at chance for nonlinear bijectives → correctly diagnosed as dual mechanism
- Linear (Gaussian-preserving) at chance: mechanism story is internally consistent
- No "unexplained magic": we understand why every cell of the bijective table looks the way it does
- Honest update: mechanism framing must say "dual mechanism (injectivity + IGCI-like marginal)"
  NOT just "injectivity asymmetry"
- No >80% push (would require post-hoc tuning): headline stays 74.7%

**Proceeding to Phase 4 (novel frontier).**

---

*Gate 3 signed off: 2026-06-15T01:43 CEST*
*Deliverable: this file (PHASE3_UNDERSTAND.md) + PHASE3_BIJECTIVE_RESULT.json*

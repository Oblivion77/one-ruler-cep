# ccd — Compression Causal Detector

The simplest known compression-based baseline for bivariate causal discovery. A general-purpose
compressor (bz2) infers **which way causality flows** between two variables — no model, no
training, zero tunable parameters. The same score magnitude also flags **hidden common causes**.

```python
from ccd import causal_direction
r = causal_direction(x, y)
print(r.direction)    # 'x->y', 'y->x', or 'confounded?'
print(r.confidence)   # |s|; larger = more confident
print(r.score)        # signed s; s > 0 => x is the cause
```

CLI:

```bash
python -m ccd data.txt     # two numeric columns: x y
python -m ccd --demo       # built-in y = x^2 + noise demo
```

## Method

```
s = C(X | sorted by Y)/C(X)  −  C(Y | sorted by X)/C(Y)

s > 0   → X causes Y
|s|     → confidence
|s| ≈ 0 → possible hidden common cause (abstain)
```

`C(·)` is the bz2-compressed size of the delta-code of the quantized, sorted sequence.
The sign is **a-priori** (pre-registered, not fitted). Intuition: a function destroys
information, so sorting samples by the *cause* makes the *effect* sequence locally smooth
(cheap to compress); sorting by the effect leaves the cause rough where the function is
many-to-one. The asymmetry in compressed size reveals the direction.

## Validation (campaign phases 0–4, all pre-registered gates PASS)

| Test | Result |
|------|--------|
| Tübingen Cause-Effect Pairs (102, official weights) | **74.7%** (p = 3.7×10⁻⁷) |
| 24-cell robustness grid (coder × levels × maxlen) | 61–81%, all above chance |
| Mooij SIM generalization (4 suites, 400 pairs) | 62–68% on 3/4, monotone abstention |
| Confounding detector (direct vs hidden common cause) | 96% top-quartile purity, p = 2.79×10⁻⁶⁸ |

`python -m ccd.reproduce` regenerates the 74.7% headline **through this package** (Phase 5 gate).
`python -m ccd.test_ccd` runs the unit tests.

## Honest limitations

- **74.7% is not state of the art.** Slope (82.4%) and Mosaic (~83%) beat it on Tübingen. The
  claim is "simplest possible baseline": one ~10-line scoring function, a standard compressor.
- **Weak in high noise.** On the GP-ANM high-noise regime (SIM-raw) it sits near 58%. It is a
  *confidence-ranked* detector — trust the top picks, abstain on the rest.
- **Confounding threshold is empirical.** `DEFAULT_CONFOUND_THRESHOLD = 0.02` was calibrated on
  synthetic pairs. Treat the `'confounded?'` verdict as a soft abstain band until you validate
  it on your own held-out data.

## Files

- `core.py` — the canonical, gate-locked implementation (`score`, `causal_direction`)
- `reproduce.py` — Phase 5 gate: reproduces 74.7% on Tübingen through the package
- `test_ccd.py` — unit tests (antisymmetry, many-to-one, confounding shift, edge cases)
- `__main__.py` — CLI

Validated defaults (`bz2`, 256 levels, 8000-sample cap, delta-of-int8, mergesort) are tied to
the published numbers — changing them invalidates the gates. Re-run pre-registration if you do.

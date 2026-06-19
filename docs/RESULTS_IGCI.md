# IGCI Baseline Head-to-Head — Results

Run 2026-06-15. Pre-registered `PREREG_BASELINE_IGCI.md`. Artifact `baseline_igci_results.json`,
script `baseline_igci.py`. 102 Tübingen pairs, official weights, 8000-cap, ties incorrect.
IGCI = slope (integral) estimator; entropy-estimator variant NOT run (scope caveat).

## Accuracy
| method | weighted a-priori |
|---|---|
| **sorted-conditional compression** | **74.66%** |
| IGCI — uniform reference (slope) | 66.06% |
| IGCI — Gaussian reference (slope, *pre-registered primary*) | 54.51% |

**Compression beats both IGCI slope variants.** It is NOT "a worse IGCI" — on this benchmark and
estimator it is clearly the stronger signal.

## Head-to-head (vs the stronger IGCI, uniform)
- **Agreement:** 65.8% of pairs. **When they agree, accuracy is 80.9%** — concordance is a real
  confidence booster over the 74.7% baseline.
- **Disagreements (33 pairs):** compression is right on **62.6%** of the disagreement weight (vs
  74.6% against the Gaussian variant). Compression wins the arguments, but not by a blowout vs uniform.
- **Signed-score rank correlation ρ = 0.358** (vs 0.262 against Gaussian): moderate. The two methods
  are *related but far from identical* — exactly what Test 3 implied (compression carries an IGCI-like
  marginal-geometry component **plus** an ANM/noise component IGCI lacks).
- **Confidence combiner:** picking whichever method is more confident reaches **76.9%** vs uniform —
  ~2.2pp above compression alone. So IGCI-uniform contributes a little orthogonal signal; the two
  are mildly complementary. (Against the weak Gaussian variant the combiner *hurts*, 72.1%, because
  trusting a near-chance method when it looks confident drags accuracy down.)

## Prediction scorecard (honest)
| prediction | outcome |
|---|---|
| IGCI accuracy 68–75% | **MISS** — Gaussian 54.5% (near chance), uniform 66.1% (below band) |
| Agreement 70–85% | **MISS (low)** — 59% (Gaussian) / 66% (uniform) |
| Disagreements ≈ 50/50 | **MISS (good way)** — compression won 63–75%; it adds *more* signal than predicted |
| ρ ≈ 0.3–0.6 | **HIT** — 0.358 |
| Oracle a few pp above best | **HIT** — 76.9% vs 74.7% (against uniform) |

## Caveats
- My pre-registered *primary* IGCI variant (Gaussian reference) underperformed badly (54.5%). I report
  it as the primary anyway and did **not** retroactively promote uniform; uniform is shown as the
  declared secondary. Published IGCI numbers vary widely by estimator/preprocessing.
- Only the slope estimator was run; the entropy-estimator IGCI was not. So "compression > IGCI" is
  scoped to *this standard estimator on Tübingen with official weights*, not a universal claim.

## Bottom line
On Tübingen, the zip-trick is **not** a re-skin of IGCI: it is more accurate than the standard
slope-IGCI, only moderately correlated with it, wins most of their disagreements, and is mildly
*complemented* by it (combiner 76.9%). The marginal-geometry signal IGCI exploits is part of what
compression reads (Test 3), but compression is reading more.

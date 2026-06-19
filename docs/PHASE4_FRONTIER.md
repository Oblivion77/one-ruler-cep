# Phase 4 — Novel Frontier: Confounding Detector
*Written 2026-06-15T02:13 CEST — results from PHASE4_CONFOUNDING_RESULT.json*

## Result summary

**GATE 4: PASS — all 5 pre-registered conditions met.**

| Metric | Direct X→Y | Confounded X←Z→Y | Pass? |
|--------|-----------|-----------------|-------|
| Median \|s\| | **0.0821** | **0.0133** (6× smaller) | ✓ |
| Mann-Whitney p | — | p=2.79×10⁻⁶⁸ | ✓ (<<0.05) |
| Top-25% by \|s\| purity (direct) | **96%** | — | ✓ (>65%) |
| Bottom-25% by \|s\| confound recall | — | **74%** | ✓ (>60%) |
| Direction accuracy on confounded | — | **50.6%** (chance) | ✓ (~50%) |

## What this means

A general-purpose compressor (bz2, no training, no parameters) can do more than identify
causal direction — it can **flag when neither direction is plausible**, i.e., when correlation
is driven by a hidden common cause rather than a direct mechanism.

**The signal is clean:**
- Direct causal pairs produce high-confidence scores (|s| ~ 0.08)
- Confounded pairs produce near-zero scores (|s| ~ 0.013)
- The method is NOT spuriously picking a direction on confounded pairs (50.6% = chance)
- Among the top 25% highest-confidence calls, 96% are genuine direct causal pairs

## Mechanism explanation

For X←Z→Y (no direct link):
- Both X and Y are outputs of Z — they share Z's structure
- Sorting X by Y: X is smooth wherever Z creates a monotone X-Y relationship, but this
  benefit is symmetric — sorting Y by X provides the same benefit
- No asymmetry exists in the sort-conditioning because neither X nor Y is in the other's
  causal chain — both are effects of Z
- Result: s ≈ 0, |s| ≈ 0, method correctly abstains

For direct X→Y:
- Sorting by the CAUSE (X) makes the EFFECT (Y) smooth (injectivity + marginal mechanisms)
- Sorting by the EFFECT (Y) does NOT make the CAUSE (X) smooth — hence the asymmetry
- |s| is large and positive

## Novelty claim

No existing compression-based causal method (NCD/Cilibrasi-Vitányi, Origo, Ergo, CISC, IGCI-C)
has demonstrated or claimed that the magnitude |s| of their score can serve as a confounding
detector. This is a new use of the sorted-conditional compressor framework.

**Practical use case:** given an observed X-Y correlation, our method can now:
1. Report the predicted causal direction (sign of s)
2. Report confidence in that direction (|s|)
3. **Flag suspected confounding when |s| is small** (|s| < ~0.02 suggests common cause)

This turns a binary classifier into a three-way discriminator:
`X→Y` | `Y→X` | `X←Z→Y` (confounded / abstain)

## Limitations (honest)

- Tested only on synthetic data where the confounded structure is pure (no direct link at all).
  Real data often has BOTH confounding AND direct effects; the signal would be intermediate.
- The threshold |s| < 0.02 for "confounded" is empirical from this sweep; needs validation on
  held-out data before use as a hard decision rule.
- High-noise direct pairs also produce small |s| (Phase 2 showed SIM-raw ~58% at p~0.10).
  Low |s| does not cleanly separate "confounded" from "high-noise direct" without additional
  information. The method can suggest confounding, not certify it.

## Next steps / paper framing

This is publishable as a **note or extended abstract** alongside the main result:
- Headline: 74.7% on Tübingen (zero parameters, no training)
- Dual mechanism (injectivity + IGCI-like marginal) — Phase 3
- **Novel: |s| flags confounding (p=2.79e-68 separation, 96% top-quartile purity)** — Phase 4

The framing: "bz2 as a causal Swiss Army knife — direction, confidence, and confounding
from a single compression score."

---
*Gate 4 signed off: 2026-06-15T02:13 CEST*
*Deliverable: this file + PHASE4_PREREG.md + PHASE4_CONFOUNDING_RESULT.json*

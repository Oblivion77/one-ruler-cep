# Phase 2 — Generalization on Mooij SIM Synthetic Suites

**Date:** 2026-06-15  
**Method:** Sorted-conditional bz2/lzma compression signal (EXACT same code as causal_real.py)  
**Data source:** Mooij et al. 2016, JMLR v17, Supplement 2 (https://jmlr.csail.mit.edu/papers/volume17/14-518/14-518-supplement2.zip)  
**Stored at:** `mooij_sim/{SIM,SIM-c,SIM-ln,SIM-G}/`  

## Suites Retrieved

All 4 suites downloaded successfully (101 files each = 100 pairs + pairmeta.txt).  
Ground truth source: `pairmeta.txt` — columns 2/3 = cause range, 4/5 = effect range (1-indexed). All SIM pairs are univariate (c_start==c_end, e_start==e_end).

| Suite  | Description                     | N pairs | Cause/Effect split |
|--------|---------------------------------|---------|-------------------|
| SIM    | GP nonlinear ANM, no confounders | 100    | 50/50             |
| SIM-c  | GP nonlinear ANM, 1 confounder  | 100     | 47/53             |
| SIM-ln | Low noise (function dominates)  | 100     | 50/50             |
| SIM-G  | Gaussian cause (nearly linear)  | 100     | 50/50             |

All pairs have N=1000 data points, well under the 8000-sample cap (no subsampling applied).

## Results — bz2 (primary coder)

| Suite  | N   | Ties | Correct | Wrong | A-priori acc | top25% | top50% | top75% | top100% |
|--------|-----|------|---------|-------|-------------|--------|--------|--------|---------|
| SIM    | 100 | 0    | 58      | 42    | **58.0%**   | 76%    | 66%    | 61%    | 58%     |
| SIM-c  | 100 | 0    | 62      | 38    | **62.0%**   | 92%    | 76%    | 68%    | 62%     |
| SIM-ln | 100 | 0    | 68      | 32    | **68.0%**   | 100%   | 82%    | 72%    | 68%     |
| SIM-G  | 100 | 0    | 68      | 32    | **68.0%**   | 92%    | 86%    | 72%    | 68%     |

## Results — lzma (secondary coder)

| Suite  | N   | Ties | Correct | Wrong | A-priori acc | top25% | top50% | top75% | top100% |
|--------|-----|------|---------|-------|-------------|--------|--------|--------|---------|
| SIM    | 100 | 3    | 42      | 55    | **42.0%**   | 56%    | 42%    | 44%    | 42%     |
| SIM-c  | 100 | 3    | 55      | 42    | **55.0%**   | 72%    | 58%    | 56%    | 55%     |
| SIM-ln | 100 | 4    | 60      | 36    | **60.0%**   | 76%    | 72%    | 65%    | 60%     |
| SIM-G  | 100 | 1    | 48      | 51    | **48.0%**   | 68%    | 60%    | 49%    | 48%     |

## Interpretation

### bz2 — passes in 3 of 4 suites

- **SIM-ln (68%)** and **SIM-G (68%)**: Clearly above chance (p ≈ 0.001 by binomial, one-tailed).  
  SIM-ln (low noise / function dominates) is exactly the regime where sorted-byte compression  
  shines: the functional relationship is sharp, so sorting by cause makes effect smooth.  
  SIM-G (Gaussian cause) also works well — likely because even with a Gaussian cause the  
  nonlinear GP function creates an asymmetric joint.

- **SIM-c (62%)**: Above chance (p ≈ 0.017) despite the confounder. Confounders add a common  
  component that is present in both directions but does not fully cancel the asymmetry created  
  by the causal function. The method is confounder-degraded but not broken.

- **SIM (58%)**: Weakest result. Marginally above chance (p ≈ 0.10 by binomial). The general  
  GP ANM suite is harder: high noise-to-function ratio means sorted residuals are not  
  dramatically smoother in the causal direction. Not a strong claim here.

### lzma — problematic on SIM and SIM-G

lzma is below chance on SIM (42%) and SIM-G (48%). On SIM-c (55%) and SIM-ln (60%) it  
remains above chance. This is consistent with Phase 1: lzma had 25 ties on Tübingen and  
a weaker headline (62.3%). lzma's dictionary-based compression seems to fit the forward  
model, misidentifying the effect as the more predictable variable in some suites.  
**bz2 is the reliable primary coder; lzma should not be used alone.**

### Abstention curve — the key honesty signal

**Does the abstention curve rise monotonically with confidence?**

bz2:
- SIM: 76 → 66 → 61 → 58% (monotone ✓ — high |s| pairs more often correct)
- SIM-c: 92 → 76 → 68 → 62% (monotone ✓ — top-25% near chance-of-random-expert level)
- SIM-ln: 100 → 82 → 72 → 68% (monotone ✓ — top-25% is PERFECT on low-noise suite)
- SIM-G: 92 → 86 → 72 → 68% (monotone ✓)

All 4 bz2 abstention curves are monotone decreasing as we include less-confident pairs.  
**The key Phase 2 honesty signal HOLDS: abstention is well-calibrated.**

lzma curves are not monotone on SIM and are globally below chance — consistent with bz2  
being the better coder for this signal.

## Comparison to Tübingen (Phase 1)

| Dataset    | bz2 acc | bz2 top-25% | Nature of difficulty                      |
|------------|---------|-------------|-------------------------------------------|
| Tübingen   | 74.7%   | 89.5%       | Real-world, diverse domains, N varies     |
| SIM-ln     | 68.0%   | 100%        | Synthetic, low noise, 1000 pts each       |
| SIM-G      | 68.0%   | 92%         | Synthetic, Gaussian cause, 1000 pts each  |
| SIM-c      | 62.0%   | 92%         | Synthetic, with confounder                |
| SIM        | 58.0%   | 76%         | Synthetic, high noise, GP nonlinear       |

The method does not uniformly improve on SIM suites vs Tübingen. The SIM base suite  
(high noise, no special structure) is harder than real data, probably because real-world  
pairs often have cleaner functional relationships. The low-noise and Gaussian variants are  
easier. This is a reasonable generalization profile — not cherry-picked, not collapsed.

## Phase 2 Verdict

**CONDITIONAL PASS.**  
bz2 signal generalizes to 3 of 4 SIM suites above chance with well-calibrated abstention.  
The SIM base suite (58%) is a weak result — marginally significant at best. The method is  
not universally strong on synthetic data, but abstention calibration holds in all cases.  
This is an honest generalization profile: the signal is real, not a Tübingen artifact,  
but it is noisier on the high-noise GP ANM regime.

**Headline for Phase 2:** bz2 sorted-conditional signal achieves 58–68% on Mooij SIM  
suites (58%/62%/68%/68% for SIM/SIM-c/SIM-ln/SIM-G), abstention curve monotone in all 4.

---
*Script: `phase2_sim.py` — reads `mooij_sim/`, uses identical qlin/dc/sc/bz2 code as causal_real.py*  
*Machine-readable: `PHASE2_RESULT.json`*

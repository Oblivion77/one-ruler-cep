# Deep dive: where the 25% miss comes from (Tübingen)

Recomputed with the canonical `ccd.score` over all 102 univariate pairs (6 multivariate skipped).

## First, the honest framing
- **Weighted accuracy = 74.66%** (the headline "74.7%"). This weights pair-families so near-duplicate pairs don't over-count.
- **Unweighted = 66.7%** — i.e. **34 of 102 pairs are actually flipped**. The raw pair-count miss is 33%, not 25%. The weighting flatters us by ~8pp.

## Finding 1 — most of the "miss" is honest abstention, not confident error
Margin |s| of wrong vs right pairs:
- WRONG: median |s| = 0.026
- RIGHT: median |s| = 0.093 (3.6× larger)

The score is **well-calibrated**: |s| tracks correctness. Drop the low-confidence pairs and accuracy climbs monotonically:

| abstain if |s| < | coverage | accuracy |
|---|---|---|
| 0.00 | 100% | 66.7% |
| 0.02 | 73% | 73.0% |
| 0.03 | 67% | 76.5% |
| 0.05 | 51% | **82.7%** |
| 0.12 | 33% | 91.2% |

At 51% coverage we hit 82.7% — matching SLOPE's 82.4% headline **on the half we commit to**. So the method is competitive with SOTA *when confident* and honestly flags the rest. ~25 of the 34 misses are near-zero ties where it's effectively saying "I don't know."

## Finding 2 — the real failure mode is DISCRETENESS, not length
Length is a non-factor (right median n=393, wrong median n=392). Cardinality is decisive:

| min unique values (either var) | accuracy | n |
|---|---|---|
| <15 (very discrete) | 0.60 | 5 |
| **15–50 (semi-discrete)** | **0.42** | **33** |
| 50–200 | 0.81 | 36 |
| >200 (continuous) | 0.79 | 28 |

The **15–50 band is below chance and holds a third of the benchmark.** Mechanism: when one variable has few levels, sorting the *other* variable by it produces long constant runs that bz2 devours, manufacturing a large spurious score. Poster child: **pair0069** — x has 17 unique values, score = **+2.42** confidently wrong (truth y→x). Same trap in pair0047 (binary effect, 2 levels) and pair0005 (28 levels).

## Finding 3 — near-deterministic monotone maps are the second weak spot
| |Spearman| | accuracy | n |
|---|---|---|
| <0.3 (weak/noisy) | 0.88 | 24 |
| 0.3–0.6 | 0.65 | 31 |
| 0.6–0.8 | 0.52 | 23 |
| >0.8 (near-bijective) | 0.62 | 24 |

Strong invertible monotone relations (pairs 0014/0015/0064, |ρ|≈0.85) compress nearly equally both ways → the ICM asymmetry the method relies on collapses → the sign is fragile and flips. This is the textbook ANM/ICM blind spot, and our compressor inherits it.

## The genuinely confident errors (|s|≥0.05, wrong) — only 9 pairs
pair0069 (+2.42), 0077 (+0.21), 0005 (−0.19), 0015 (−0.11), 0064 (−0.085), 0097 (−0.077), 0002 (−0.065), 0014 (−0.059), 0047 (+0.051).
Every one is either discrete/low-cardinality or strongly monotone — the two modes above. There is no third mystery category.

## Takeaways
1. The 25% (really 33% by pair count) is **two identifiable modes** — discreteness (esp. 15–50 levels) and near-bijective monotonicity — plus a large honestly-abstained tie zone.
2. The score is calibrated; an abstain band is the cheapest real win (already half-built as the confound threshold).
3. A principled fix would target the discreteness artifact specifically (e.g. cardinality-aware normalization or dithering before delta-coding) — but that's a *new* pre-registered experiment, not a tweak, and prior boost attempts all failed the gate. Recommend treating this as documentation of limits, not a re-opening.

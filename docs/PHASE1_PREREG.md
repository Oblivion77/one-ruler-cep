# PHASE 1 PRE-REGISTRATION — locked before any further tuning

**Locked:** 2026-06-15 00:12 CEST, from the exact `causal_real.py` that produced the 74.7% result.
Anything below is FROZEN. Any later change is a *new* registered variant, reported separately —
we do not retro-fit this config to the benchmark.

## Frozen method (sorted-conditional compression)
- **Quantization:** linear, 256 levels, per-variable min–max (`qlin`). Constant series → all zeros.
- **Conditional code:** sort `val` by `key` with **stable mergesort**, first-difference as int8,
  compress the byte stream. `sc(key,val) = C( diff(val[argsort(key)]) )`.
- **Marginal code:** `dc(q) = C( diff(q) )` (int8 first-difference of the unsorted quantized series).
- **Compressor:** `bz2.compress(·, 9)` (primary). `lzma` preset 9|EXTREME (secondary, reported).
- **Score:** `s = sc(qy,qx)/max(C(x),1) − sc(qx,qy)/max(C(y),1)`.
- **Decision rule (A-PRIORI, no fitting):** `s > 0 ⇒ X→Y`. `s = 0` is a tie (counted as wrong,
  never as correct). **Confidence = |s|** → drives the abstention curve.

## Frozen inclusion / preprocessing
- Use only pairs with scalar cause AND scalar effect (`c0==c1` and `e0==e1`) — bivariate only.
- Require ≥50 samples. Subsample series >8000 pts to 8000 via `np.linspace` index (deterministic).
- **Weighting:** official Tübingen `pairmeta.txt` weights (column 6). Weighted accuracy is THE metric.

## Frozen evaluation (the real deliverables)
1. **A-priori weighted accuracy** on all eligible pairs (no sign fitting). This is the headline.
2. **Out-of-sample** check: 200× split-half, learn sign on train half, score test half (sanity
   that the a-priori sign is the better one; reported, not the headline).
3. **Abstention / accuracy-vs-coverage curve:** sort by |s|, report weighted acc at top
   25/50/75/100% coverage. Must rise monotonically toward high confidence or the signal is suspect.
4. **Exact binomial p-value** vs chance=0.5.
5. **Robustness sweep (registered axes):** compressor ∈ {bz2, lzma, zstd, ppmd/brotli if available};
   quantization levels ∈ {64,128,256,512}; max-length ∈ {2000,4000,8000}. Report the full grid;
   the headline config stays bz2/256/8000. A method that only works at one knob setting is fragile —
   we say so.

## GATE 1 (honest stop condition)
If, under official Tübingen weighting + the frozen a-priori rule, weighted accuracy is not
clearly above chance (≥~65% with p<0.01) on a fair reading, OR the abstention curve does not rise
with confidence → report that plainly and do NOT escalate claims. Current locked numbers to beat:
**bz2 a-priori 74.7%, OOS 74.8%, p=3.7e-7, abstention 89/88/78/75%.**

## Known caveats to address in Phase 1 (not yet done — flagged honestly)
- Confirm our `pairmeta` weight column matches the official Mooij-2016 weights (some releases store
  weight in a different column / normalize differently). Verify before quoting "weighted".
- "Matches published 63–80%" must be stated as *same 102 pairs, same weighting* or not at all.
- The 8000-pt linspace subsample is a deterministic choice; check headline is stable to it.

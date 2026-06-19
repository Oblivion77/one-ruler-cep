# Where the method ranks vs the real field (Tübingen cause-effect pairs)

> **⚠️ SUPERSEDED 2026-06-16 — read `slope-authors/RESULTS_SLOPE_AUTHORS_CODE.md` for the authoritative numbers.**
> The "published numbers" used below are now corrected by same-hands runs: **RECI's 77.5% is a
> mis-attribution** (true CEP value ≈70.7%, authors' Table 3) and **SLOPE's 82.4% is a decided-subset
> score** — running the authors' *own* released code forced-to-decide gives **77.2%** (and scoring
> their own stored output decided-only reproduces 81.7% ≈ 82.4%). Under one forced-decision ruler:
> **SLOPE 77.2% ≳ ours 74.7% > RECI 70.7% > IGCI 66.1%** — ours is a statistical tie with SLOPE, not
> "clearly beaten." The "we are NOT state of the art / two methods clearly beat us" framing below is
> the old, wrong reading; do not cite it. The live page + CausalBench paper carry the corrected story.

Wietse asked the decisive question: we beat IGCI, but IGCI isn't the state of the art — do we beat
the *real* rivals (SLOPE, CISC, ORIGO, RECI)? Honest answer below.

## Two ways to compare, and why we use published numbers

1. **Same-subset re-run (gold standard).** Re-implement each rival and run it on our exact 102
   pairs + weighting. We did this for IGCI (it's a pure algorithm) — compression 74.7% vs IGCI
   66.1%/54.5%. We *attempted* it for CISC (`baseline_cisc.py`): faithful multinomial-NML
   stochastic complexity (Kontkanen–Myllymäki regret), but CISC is a **discrete** method and a
   quick reimplementation + discretization of continuous data scores **below chance (≈35%)** — that
   reflects our crude continuous adaptation, **not CISC's real ability**, so we DISCARD it as
   unfaithful rather than report an unfair number. A trustworthy CISC/SLOPE/ORIGO re-run needs the
   authors' own implementations (Java/R) with their continuous handling — out of scope for a quick pass.
2. **Published Tübingen accuracies (what we use below).** The standard way these methods are
   compared. CAVEAT: published numbers are on 98–99 pairs with each paper's own weighting, not our
   exact 102-pair weighted subset — so treat ±a few points as noise, not a clean head-to-head.

## The ranking (published Tübingen accuracy, ~98–102 pairs)

| Method | Tübingen acc | Family | Source |
|---|---|---|---|
| **SLOPE** (Marx & Vreeken 2017) | **82.4%** (90% top-74) | analytic MDL regression | arXiv:1709.08915 |
| **RECI** (Blöbaum et al. 2018) | **77.5%** | regression-error asymmetry | arXiv:1802.06698 |
| **— our method —** | **74.7%** | off-the-shelf compressor (bz2) | this work |
| RESIT | ~71% | additive-noise residual indep. | via SLOPE paper |
| IGCI | ~62.6% (our run 66.1%) | info-geometric slope | Mooij 2016 / our run |
| ANM | ~59.5% | additive-noise | RECI paper |
| CURE | ~56% | unsupervised regression | SLOPE paper |
| ORIGO / ERGO (Vreeken) | ~52% AUROC (near chance) | real PACK compressor, binary/trees | CCM paper arXiv:2010.09336 |
| CCM (LZ / Effort-To-Compress) | ~50–55% | grammar compression | arXiv:2010.09336 |

## Honest verdict

- **We are NOT state of the art.** Two methods clearly beat us: **SLOPE (82.4%)**, the strongest
  analytic-MDL method, and **RECI (77.5%)**, a regression-error method. "Competitive," yes;
  "best," no.
- **We are best-in-class among *compression* methods.** Every method that uses an actual
  compressor or grammar-compression on Tübingen — ORIGO, ERGO, CCM/LZ/ETC — lands **near chance
  (~50–55%)**. Our 74.7% is ~20 points above all of them. That's the genuinely notable result:
  the off-the-shelf-compressor route, done our way (sort + delta-code + quantize), works far better
  than the published compressor-based methods, and lands in the same league as the analytic-MDL and
  regression methods without their machinery.
- **Net positioning:** "a parameter-free, zero-training compressor baseline that is competitive
  with regression/MDL methods and decisively beats prior compression-based methods — while trailing
  the best analytic-MDL method (SLOPE)." That is both honest and still a good story.

## Caveats (do not overstate)
- Published-number comparison, not same-subset; ±a few points is noise.
- SLOPE/RECI margins over us (≈3–8pp) are within the range where pair-subset/weighting differences
  matter; we should not claim we "match" SLOPE, but RECI is close enough that a same-subset run
  could go either way.
- Our same-subset CISC reimplementation failed fidelity (below chance) and is explicitly NOT used.

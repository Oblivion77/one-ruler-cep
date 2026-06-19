# One Ruler: A Same-Hands Re-Evaluation of Bivariate Causal Direction on Tübingen

Code and data for the paper:

> **One Ruler — a same-hands re-evaluation of bivariate causal direction on the
> Tübingen CEP, with a parameter-free compression baseline.**
> Wietse Stienstra. Working paper, June 2026. `paper/one-ruler-cep.pdf`.

## TL;DR

The Tübingen Cause-Effect Pairs benchmark (Mooij et al. 2016, JMLR 17:1–102) is
routinely cited as the apples-to-apples bivariate-causal-discovery benchmark,
but **published headlines on it use different protocols** (pair subsets, weightings,
decision rates). We re-evaluate every available method under a **single,
strict, same-hands protocol**:

- the 102 weighted, eligible pairs (Mooij 2016 col-6 weights, pair105 excluded as multivariate),
- **forced decision** — no abstention, no threshold tuning,
- no method-specific subset selection,

and report the resulting ranking against the published numbers. The headline
finding is methodological, not algorithmic: same-hands accuracies are
meaningfully different from the literature numbers.

As a calibration anchor we also introduce **the simplest possible compression
baseline** — a sorted-conditional `bz2` score with zero fitted parameters — and
show it reaches **74.66 % weighted (p = 3.7 × 10⁻⁷)**, mid-range vs. the
published model-based baselines.

## One-command reproduction

```bash
git clone <this repo>
cd one-ruler-cep
./reproduce.sh
```

Runs end-to-end in ~3 minutes on a 2020-era laptop. No GPU. No network access
needed after `pip install`. Re-creates every headline number in Table 1 of the
paper.

Tested on Python 3.11, numpy 2.x, scipy 1.13, scikit-learn 1.5 (Ubuntu 22.04 +
macOS 14).

## Headline numbers

| Method | Headline (paper) | Same-hands (this repo) | Δ |
|---|---|---|---|
| Sorted-conditional bz2 (this paper) | — | **74.66 %** | new |
| Sorted-conditional lzma (this paper) | — | 62.27 % | new |
| SLOPE (Marx & Vreeken 2017) | 82.4 % | 73.90 %† | −8.5 |
| IGCI (Janzing et al. 2012) | 74.4 % | 66.06 % | −8.3 |
| CISC (Budhathoki & Vreeken 2017) | 79.7 % | 17.5 % top‑K | n/a‡ |

† Faithful reimplementation of the SLOPE MDL score (paper Algorithm 1) on the
exact 102-pair weighted set, with no abstention. The published 82.4 % headline
reproduces only on a decided subset under a different weighting.

‡ CISC's published headline is on its native categorical benchmark, not on
weighted Tübingen; we report only the binned-Tübingen score here for
completeness. See `docs/PHASE0_LITREVIEW.md` for the full placement.

Re-run any single number with the script of the same name (e.g.
`python3 slope_repro.py`).

## Repository layout

```
one-ruler-cep/
├── README.md                  ← you are here
├── reproduce.sh               ← one-command full reproduction
├── requirements.txt
├── LICENSE                    ← MIT
├── paper/
│   ├── one-ruler-cep.pdf      ← the working paper
│   └── paper.tex              ← LaTeX source
├── tuebingen/                 ← Mooij 2016 CEP benchmark data (102 pairs + meta)
├── causal_real.py             ← the headline method (< 60 lines, the whole thing)
├── slope_repro.py             ← same-hands SLOPE re-evaluation
├── baseline_igci.py           ← same-hands IGCI re-evaluation
├── baseline_cisc.py           ← same-hands CISC re-evaluation
├── reci_faithful_v3.py        ← same-hands RECI re-evaluation
├── bootstrap_ci.py            ← bootstrap CIs for the headline number
├── ensemble_causal.py         ← ensemble baseline (Phase 3)
├── error_analysis.py          ← per-pair failure-mode analysis
├── generalize_synth.py        ← Mooij SIM-suite generalization (Phase 2)
├── sachs_test.py              ← Sachs-2005 sanity check
├── ccd/                       ← shared loader / scoring core
├── results/                   ← JSON outputs from a clean run (committed for diff)
└── docs/
    ├── FINAL_REPORT.md        ← campaign overview, all 5 phases
    ├── PHASE0_LITREVIEW.md    ← literature placement
    ├── PHASE1_PREREG.md       ← pre-registered Tübingen evaluation
    ├── PHASE2_GENERALIZE.md   ← Mooij SIM-suite generalization
    ├── PHASE3_UNDERSTAND.md   ← mechanism analysis (dual mechanism)
    ├── PHASE4_FRONTIER.md     ← confounding-detector novel extension
    ├── EXTENDED_BENCHMARKS_2026-06-16.md
    └── CAMPAIGN_LOG.md        ← full audit trail
```

## The method, in 10 lines

```python
def score(x, y, q=256):
    qx, qy = quantize(x, q), quantize(y, q)
    C = lambda b: len(bz2.compress(b))
    dc = lambda q: C(np.diff(q.astype(np.int16)).astype(np.int8).tobytes())
    sc = lambda key, val: dc(val[np.argsort(key, kind="mergesort")])
    bx, by = dc(qx), dc(qy)
    s = sc(qy, qx) / bx - sc(qx, qy) / by
    return ("X→Y" if s > 0 else "Y→X"), abs(s)
```

That is the whole method. No training, no hyperparameter on any causal
benchmark, no model selection. The full reference implementation is in
`causal_real.py` (~60 lines including loading and weighting).

## Honest limitations

1. **74.7 % is not SOTA.** SLOPE's published headline (82.4 %) and Mosaic
   (~83 %) beat us on Tübingen. The contribution here is methodological
   (same-hands protocol) plus a "simplest possible baseline" calibration anchor.
2. **High-noise regime is weak.** SIM-raw (GP-ANM, heavy noise) hovers near
   chance. See `docs/PHASE2_GENERALIZE.md`.
3. **Same-hands ranking is not a SOTA claim.** A lower same-hands SLOPE number
   does not imply SLOPE is worse than its paper claims — it implies that
   forced-decision on the full 102-pair set is a stricter protocol than the
   one underlying the 82.4 % headline. We are flagging the protocol gap, not
   re-ranking the methods.
4. **No new theory.** This is an evaluation paper.

## Citation

```bibtex
@unpublished{stienstra2026oneruler,
  author = {Stienstra, Wietse},
  title  = {One Ruler: A Same-Hands Re-Evaluation of Bivariate Causal Direction
            on Tübingen, with a Parameter-Free Compression Baseline},
  year   = {2026},
  note   = {Working paper, arXiv submission pending endorsement}
}
```

## License

Code: MIT (see `LICENSE`).
Tübingen CEP data: redistributed under the original Mooij-2016 terms (research
use, attribution to the curators).

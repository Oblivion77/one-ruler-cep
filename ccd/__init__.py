"""
ccd — Compression Causal Detector.

The simplest known compression-based baseline for bivariate causal discovery.
A general-purpose compressor (bz2) infers causal direction from data alone — no model,
no training, zero tunable parameters. The same score magnitude flags hidden common causes.

Validated through the causal-compression campaign (phases 0-4, all pre-registered gates PASS):
  - Tubingen Cause-Effect Pairs: 74.7% weighted accuracy (p=3.7e-7)
  - 24-cell robustness grid: 61-81%, all above chance
  - Mooij SIM generalization: 62-68% on 3/4 suites
  - Confounding detector: 96% top-quartile purity, p=2.79e-68 separation

Core entry point:
    >>> from ccd import causal_direction
    >>> r = causal_direction(x, y)
    >>> r.direction      # 'x->y', 'y->x', or 'confounded?'
    >>> r.confidence     # |s|, larger = more confident
    >>> r.score          # signed s; s>0 => x is cause

Method:
    s = C(X | sorted by Y)/C(X) - C(Y | sorted by X)/C(Y)
    s > 0  -> X causes Y ;  |s| -> confidence ;  |s| ~ 0 -> possible hidden common cause.
"""
from .core import causal_direction, score, CausalResult, DEFAULT_CONFOUND_THRESHOLD

__all__ = ["causal_direction", "score", "CausalResult", "DEFAULT_CONFOUND_THRESHOLD"]
__version__ = "0.1.0"

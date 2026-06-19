"""
ccd.core — the validated sorted-conditional compression score.

This is the SINGLE canonical implementation. It is byte-for-byte faithful to the campaign's
validated `causal_real.py` (Tubingen 74.7%) and `phase4_confounding.py` (confounding p=2.79e-68):
same compressor (bz2 level 9), same quantization (256 linear levels), same delta-of-int8 coding,
same 8000-sample cap, same mergesort. Do not "improve" the defaults without re-running the
pre-registered gates — the numbers are tied to these exact choices.
"""
from __future__ import annotations
import bz2
import lzma
from dataclasses import dataclass
import numpy as np

# Pre-registered, gate-locked defaults. Changing these invalidates the published numbers.
DEFAULT_LEVELS = 256
DEFAULT_MAXLEN = 8000
DEFAULT_CODER = "bz2"
# Empirical confounding threshold from Phase 4 (synthetic). |s| below this => possible hidden
# common cause. HONEST CAVEAT: calibrated on synthetic pairs; treat as a soft abstain band,
# not a hard rule, until validated on your own held-out data.
DEFAULT_CONFOUND_THRESHOLD = 0.02


def _compressor(coder: str):
    if coder == "lzma":
        preset = 9 | lzma.PRESET_EXTREME
        return lambda b: len(lzma.compress(b, preset=preset))
    if coder == "bz2":
        return lambda b: len(bz2.compress(b, 9))
    raise ValueError(f"unknown coder {coder!r} (use 'bz2' or 'lzma'; bz2 is the validated default)")


def _quantize(x: np.ndarray, levels: int) -> np.ndarray:
    x = np.asarray(x, float)
    lo, hi = np.nanmin(x), np.nanmax(x)
    if hi - lo < 1e-12:
        return np.zeros(len(x), np.uint8)
    return np.clip(((x - lo) / (hi - lo) * (levels - 1)).round(), 0, levels - 1).astype(np.uint8)


def _delta_code(comp, q: np.ndarray) -> int:
    """Compressed size of the delta-code of an already-quantized sequence."""
    return comp(np.diff(q.astype(np.int16)).astype(np.int8).tobytes())


def _sorted_conditional(comp, key: np.ndarray, val_q: np.ndarray) -> int:
    """Compressed size of val, delta-coded after sorting by key."""
    idx = np.argsort(key, kind="mergesort")
    return comp(np.diff(val_q[idx].astype(np.int16)).astype(np.int8).tobytes())


def score(x, y, *, coder: str = DEFAULT_CODER, levels: int = DEFAULT_LEVELS,
          maxlen: int = DEFAULT_MAXLEN) -> float:
    """Signed sorted-conditional compression score.

        s = C(x | sorted by y)/C(x) - C(y | sorted by x)/C(y)

    s > 0  => x is the cause.  |s| => confidence.  |s| ~ 0 => possible hidden common cause.
    Sign is a-priori (pre-registered, not fitted).
    """
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    if len(x) != len(y):
        raise ValueError(f"x and y must be the same length ({len(x)} != {len(y)})")
    if len(x) > maxlen:
        idx = np.linspace(0, len(x) - 1, maxlen).astype(int)
        x, y = x[idx], y[idx]
    comp = _compressor(coder)
    qx, qy = _quantize(x, levels), _quantize(y, levels)
    bx = max(_delta_code(comp, qx), 1)
    by = max(_delta_code(comp, qy), 1)
    # NOTE: sort by the QUANTIZED key (qy/qx), not the raw float. Quantized keys have ties;
    # stable mergesort breaks them by original index. Sorting by raw floats changes that tie
    # ordering and shifts the score ~0.6pp off the validated 74.7%. Faithful to causal_real.py.
    return _sorted_conditional(comp, qy, qx) / bx - _sorted_conditional(comp, qx, qy) / by


@dataclass
class CausalResult:
    score: float          # signed s; s>0 => x is cause
    confidence: float     # |s|
    direction: str        # 'x->y', 'y->x', or 'confounded?'
    confounded: bool      # True if |s| below the confound threshold

    def __str__(self) -> str:
        return f"{self.direction}  (s={self.score:+.4f}, confidence={self.confidence:.4f})"


def causal_direction(x, y, *, coder: str = DEFAULT_CODER, levels: int = DEFAULT_LEVELS,
                     maxlen: int = DEFAULT_MAXLEN,
                     confound_threshold: float = DEFAULT_CONFOUND_THRESHOLD) -> CausalResult:
    """Infer causal direction between two 1-D samples using only a compressor.

    Returns a CausalResult. When |s| is below `confound_threshold`, direction is reported as
    'confounded?' (abstain) because direct-cause and common-cause structures both give s~0.

    >>> import numpy as np
    >>> rng = np.random.default_rng(0)
    >>> x = rng.standard_normal(2000)
    >>> y = x**2 + 0.3*rng.standard_normal(2000)   # x -> y (many-to-one)
    >>> causal_direction(x, y).direction
    'x->y'
    """
    s = score(x, y, coder=coder, levels=levels, maxlen=maxlen)
    conf = abs(s)
    if conf < confound_threshold:
        direction = "confounded?"
        confounded = True
    else:
        direction = "x->y" if s > 0 else "y->x"
        confounded = False
    return CausalResult(score=float(s), confidence=float(conf),
                        direction=direction, confounded=confounded)

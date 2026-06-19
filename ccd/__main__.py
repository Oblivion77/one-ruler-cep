"""CLI: echo two whitespace/CSV columns into `python -m ccd` to get a causal verdict.

    python -m ccd data.txt          # two columns x y
    python -m ccd --demo            # built-in x->y demo
"""
import sys
import numpy as np
from .core import causal_direction


def _load(path):
    d = np.loadtxt(path)
    if d.ndim != 2 or d.shape[1] < 2:
        raise SystemExit("expected a file with at least two numeric columns (x y)")
    return d[:, 0], d[:, 1]


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "--demo":
        rng = np.random.default_rng(0)
        x = rng.standard_normal(2000)
        y = x ** 2 + 0.3 * rng.standard_normal(2000)
        print("demo: y = x^2 + noise  (true direction x->y)")
        print(" ", causal_direction(x, y))
        return 0
    x, y = _load(argv[0])
    print(causal_direction(x, y))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

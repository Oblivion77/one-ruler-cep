#!/usr/bin/env bash
# One-command reproduction of every headline number in the paper.
# Runs end-to-end in ~3 minutes on a 2020-era laptop. No GPU, no network needed
# after pip install. Outputs JSON next to each script + writes a summary table at
# the end. Tested on Python 3.11 + numpy 2.x + scipy 1.13 + scikit-learn 1.5.

set -e
cd "$(dirname "$0")"

echo "==> Checking Python dependencies (numpy, scipy, scikit-learn)"
if python3 -c "import numpy, scipy, sklearn" 2>/dev/null; then
    echo "    All deps already importable in system Python — skipping install."
elif [ -d ".venv" ]; then
    echo "    Activating existing .venv"
    # shellcheck disable=SC1091
    source .venv/bin/activate
elif python3 -m venv .venv 2>/dev/null; then
    echo "    Created fresh .venv; installing deps"
    # shellcheck disable=SC1091
    source .venv/bin/activate
    python3 -m pip install -q --upgrade pip
    python3 -m pip install -q -r requirements.txt
else
    echo "    Falling back to pip install --user (no venv tools available)"
    python3 -m pip install -q --user -r requirements.txt || {
        echo
        echo "ERROR: could not install Python dependencies."
        echo "On Debian/Ubuntu, run: sudo apt install python3-venv python3-numpy python3-scipy python3-sklearn"
        echo "Or in any conda/pyenv env: pip install -r requirements.txt"
        exit 1
    }
fi

echo
echo "==> [1/4] Headline: sorted-conditional bz2 on Tubingen (causal_real.py)"
python3 causal_real.py

echo
echo "==> [2/4] Baseline: IGCI (Janzing et al. 2012) under our same-hands protocol"
python3 baseline_igci.py | tail -10

echo
echo "==> [3/4] Baseline: CISC (Budhathoki & Vreeken 2017) under our same-hands protocol"
python3 baseline_cisc.py | tail -10

echo
echo "==> [4/4] SLOPE (Marx & Vreeken 2017) faithful re-implementation, forced decision"
python3 slope_repro.py | tail -5

echo
echo "================================================================"
echo "Summary (compare against Table 1 in paper/one-ruler-cep.pdf):"
echo "================================================================"
python3 - <<'PY'
import json, os
def grab(path, key=None, default="?"):
    if not os.path.exists(path): return default
    try:
        d = json.load(open(path))
        return d if key is None else d.get(key, default)
    except Exception:
        return default

cr = grab("CAUSAL_REAL_RESULT.json")
print(f"  sorted-conditional bz2 (ours)   weighted = {cr.get('bz2', {}).get('apriori', 0)*100:5.2f}%  (paper: 74.66%)")
print(f"  sorted-conditional lzma (ours)  weighted = {cr.get('lzma', {}).get('apriori', 0)*100:5.2f}%  (paper: 62.27%)")
print("  IGCI / CISC / SLOPE printouts above — compare against paper Table 1.")
PY
echo
echo "Done. See docs/FINAL_REPORT.md for the full campaign log."

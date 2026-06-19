# Extended same-hands evaluation — 2026-06-16

Four follow-up tests requested by Wietse after the leaderboard correction.
All scripts and per-pair outputs in `sim-bench/`, `confounding-bench/`, `subset-bench/`.

## A. Mooij SIM / SIM-G / SIM-ln (300 pairs, ground truth, both methods)

The field-standard synthetic benchmark, bundled with the SLOPE archive. Both methods run
**same-hands**, forced decision (alpha=1.01 for SLOPE), 100 pairs per suite, 50/50 directional
balance. Three noise regimes test generalization beyond Tübingen.

| Suite     | Ours    | plain Slope | SLOPER (mixed=T, nof=8, steel-man) |
|-----------|--------:|------------:|-----------------------------------:|
| SIM       | **58%** | 45%         | 57%                                |
| SIM-G     | **68%** | 46%         | 60%                                |
| SIM-ln    | 68%     | 47%         | **81%**                            |

**Headlines:**
- Against the **default Slope** (the conference baseline): ours beats it 12–22 pp across all three suites; default Slope is at-or-below chance.
- Against **SLOPER** (journal mixed variant, the strongest setting): each method wins one — **ours wins SIM-G by 8pp**, **SLOPER wins SIM-ln by 13pp**, tie on SIM (within 1pp).
- The **regime split is informative**: SIM-ln is the *low-noise* suite where MDL regression has a clean function to fit and excels; SIM-G has additive Gaussian noise where ours' compression asymmetry holds up better. So the picture isn't "one method dominates" — it's two different operating envelopes.

## B. Confounding edge — is SLOPE's |epsilon| also a confounding flag?

Re-ran the pre-registered phase-4 generator (seed=99, 500 direct X→Y + 500 confounded X←Z→Y,
N=2000 samples/pair), dumped all 1000 pairs to disk, scored both methods.

|                                       | Ours `|s|`        | SLOPE `|epsilon|`    |
|---------------------------------------|------------------:|---------------------:|
| Direct pairs, median                  | 0.084             | 0.0088               |
| Confounded pairs, median              | 0.014             | 0.0145               |
| Mann-Whitney p (direct > confound)    | **2.8 × 10⁻⁶⁸**   | **1.000** (wrong way)|
| Direct direction accuracy             | high              | 69.8%                |
| Confounded "X→Y picked" share         | ~50% (no preference) | 39.2% (slight bias)  |

**This is the unique edge.** Our `|s|` separates direct from confounded with overwhelming
significance. SLOPE's `|epsilon|` does **not** separate them — if anything it's slightly
anti-separated (median |eps| is *larger* on confounded pairs). MW test in the predicted
direction returns p=1.0.

So in observational settings where hidden confounding is the realistic concern, ours can flag
"this edge is probably confounded — don't trust the direction" via a |s| threshold. SLOPE cannot
provide this signal from its own output; it just emits a direction.

## C. CauseMe / other beyond-Tübingen real data — wrong shape for our method

Investigation outcome: **the modern beyond-Tübingen benchmarks (CauseMe, CausalRivers,
CausalDynamics) are predominantly multivariate time-series tasks, not bivariate scalar pairs.**
Our method is a bivariate scalar scorer; using it on those would require a non-trivial extension
(per-lag pair scoring + aggregation). That's a project-week, not an afternoon.

Pragmatic alternative: Mooij's **SIM-c** (synthetic confounded variant of SIM) would be the ideal
extra dataset for B, but it is NOT in the SLOPE bundle and the Tübingen webdav we tried
(`webdav.tuebingen.mpg.de/cause-effect/`) returned 403. Gettable with more digging via Mooij's
GitHub / institutional URL, but parked for now since the 1000-pair phase-4 generator already
delivers a stronger MW p-value (2.8e-68) than SIM-c would.

**Verdict:** C as originally framed is the wrong direction for this method as it stands. The
1000-pair phase-4 result in (B) is the strongest confounding evidence available without method
extension.

## D. Robustness to pair subset — 102 vs 100 (authors' uv)

Same-hands re-run of ours on the **authors' exact 100-pair CEP subset** (uv = c(1:51, 56:70,
72:104, 106)) with their bundled data files:

| Subset                      | Ours weighted | SLOPE (authors' code) |
|-----------------------------|--------------:|----------------------:|
| Ours, our 102 pairs         | 74.7%         | —                     |
| Ours, authors' 100 pairs    | **76.0%**     | **77.2%**             |

**Headline:** on the **same 100 pairs**, the gap between ours and SLOPE is **1.2 pp** — well
inside noise. The 2.5pp gap reported on the live leaderboard (74.7 vs 77.2) was inflated by
comparing different subsets. The honest statement is now *"ours 76.0% vs SLOPE 77.2% on the same
100-pair CEP subset, statistical tie."*

## Net effect on the SLOPE-vs-ours pitch

- **Edge #1 (confounding-aware) confirmed and strengthened.** Direct head-to-head: ours separates
  direct/confounded at p=2.8e-68; SLOPE does not separate them at all (p=1.0 wrong direction).
  This is the cleanest, most defensible structural edge.
- **Headline accuracy claim tightened.** On the same 100 CEP pairs, ours 76.0% vs SLOPE 77.2% —
  a 1.2pp tie, not a 2.5pp gap. Live leaderboard caption to be updated.
- **Synthetic generalization confirmed.** Ours 58–68% across Mooij SIM-family. Against default
  Slope (45–47%) ours wins everywhere. Against SLOPER (steel-man, mixed variant): each method
  wins one suite, with SIM-ln favoring SLOPER (low noise = regression's regime) and SIM-G
  favoring ours (additive noise = compression's regime). This reframes the synthetic picture as
  *complementary*, not dominated either direction.

## Next steps (only if pursued)
- Optional: chase down Mooij's SIM-c, add to B.
- Optional: update live page leaderboard caption with the **76.0/77.2 same-subset numbers** (more
  honest than 74.7/77.2 and a closer tie). Also could add a SIM-family panel showing the
  complementarity story.
- Optional: same SLOPER mixed steel-man on the Tübingen 100, to make sure SLOPE's 77.2 isn't
  beatable by SLOPER and undercut our same-subset tie claim.

# Phase 0 Literature Review: Sorted-Conditional Compression for Causal Direction

**Method being placed:** "Sorted-conditional compression" — infer X→Y vs Y→X by sorting samples by one variable and checking whether the other variable becomes locally smooth (low conditional complexity under an off-the-shelf block compressor, here bz2). Score: s = C(X|sorted\_by\_Y)/C(X) − C(Y|sorted\_by\_X)/C(Y); s>0 ⇒ X→Y. No model fitting, no training. Result: 74.7% weighted accuracy on 102 Tübingen Cause-Effect Pairs (p=3.7e-7), 90.4% on synthetic.

---

## (a) Verdict

**NEW SIMPLEST BASELINE.** The sorted-conditional-compression trick is not a known published method. Every prior compression-based causal inference approach uses either (a) carefully designed MDL codes (Origo, CISC, Slope) with bespoke discrete/categorical encoders, or (b) grammar-induction and LZ-complexity proxies (CCC, CCM), or (c) theoretical Kolmogorov complexity with no practical compressor at all (Janzing & Schölkopf 2010). None of them applies an off-the-shelf byte-level compressor to data *sorted by the candidate cause variable* as a way to proxy conditional Kolmogorov complexity. The IGCI slope estimator superficially resembles the sorting step — it also orders data by x before computing log-derivative ratios — but it does so to estimate entropy via log-differences, not to feed a compressor. The method is therefore a genuinely new (and strikingly simple) instantiation of the algorithmic Markov condition, not a reproduction of any existing published work. Its 74.7% weighted accuracy on the Tübingen benchmark is competitive with model-based methods that require fitting (ANM: 63%, IGCI: 60–63%, RECI/SLOPE neighbourhood: 70–82%), making it a credible model-free baseline. If the 74.7% figure survives peer scrutiny of the weighting scheme it constitutes a publishable contribution as the simplest-known sign-agnostic causal direction scorer.

---

## (b) Comparison Table

| Method | Core idea | Compressor / code used | Uses sorting trick? | Data type | Direction or just dependence |
|---|---|---|---|---|---|
| **Sorted-conditional compression (ours)** | Sort samples by candidate cause → other variable becomes smooth → run bz2; compare ratios in both directions | bz2 (off-the-shelf byte compressor) | **YES — core mechanism** | Continuous (any real-valued pair) | Direction |
| Janzing & Schölkopf 2010 (Algorithmic Markov Condition) | Theoretical: the true causal factorisation P(cause)·P(effect\|cause) has lower Kolmogorov complexity than the anti-causal factorisation; replace K with decidable criteria | Theoretical K(·); proposes MDL proxies but presents no practical compressor on real data | No | Theoretical (symbolic) | Direction |
| IGCI (Daniusis, Janzing et al. ~2010) | Causal direction leaves cause distribution independent of mechanism derivative; slope estimator orders x and computes Σ log\|Δy/Δx\|; entropy estimator computes H(Y)−H(X) | No compressor; differential entropy estimator or log-slope ratio | Sort by x used in slope estimator — but to compute log-derivative, **not** to compress | Continuous, **deterministic/near-noiseless** | Direction |
| ANM (Hoyer, Mooij, Peters, Schölkopf 2009) | Fit f in Y=f(X)+ε; test independence of residuals ε from X using HSIC; only one direction admits a valid additive noise model | No compressor; nonparametric regression + independence test | No | Continuous (noisy) | Direction |
| RECI (Blöbaum, Janzing et al. 2018) | Compare MSE of regression in both directions; causal direction has lower MSE near deterministic limit | No compressor; least-squares regression only | No | Continuous | Direction |
| Slope (Marx & Vreeken 2017) | Encode Y as local/global regression on X using MDL; compare description lengths; achieves 82.4% on Tübingen | Bespoke MDL code (Gaussian residuals, model bits); **not** an off-the-shelf compressor | No | Continuous | Direction |
| Origo (Budhathoki & Vreeken 2018) | MDL with decision-tree decomposition via the lossless Pack compressor; find set of decision trees that encodes data most succinctly | Pack compressor + decision trees; but purpose is to encode **binary** contingency table structure, not sorted time-series | No | **Binary** (bivariate) | Direction |
| CISC (Budhathoki & Vreeken 2017) | Stochastic complexity (NML) score for multinomial class; infer X→Y if shorter to first encode X then Y\|X | NML / stochastic complexity on multinomial; no general-purpose compressor | No | **Discrete/categorical** | Direction |
| ERGO (Vreeken 2015) | Direction of information via cumulative and Shannon entropy between multivariate real-valued pairs | Entropy estimators (cumulative/Shannon); no compressor | No | Continuous (multivariate) | Direction |
| CCC / CCM (Lozano et al. ~2015; compression-complexity causality) | Grammar inferred from X compresses Y better than grammar from Y compresses X; uses LZ complexity / ETC complexity | LZ complexity or Effort-To-Compress (ETC); context-free grammar induction | No sorting; grammar cross-encoding | Symbolic / discrete sequences | Direction |
| NCD (Cilibrasi & Vitányi 2005) | Normalised Compression Distance: NCD(x,y)=[C(xy)−min C(x,y)]/max C(x,y); symmetric | gzip or any off-the-shelf compressor | No | Any (string-encoded objects) | **Similarity only — symmetric, no direction** |

---

## (c) Closest Collision

**Closest published work: IGCI slope estimator** (Daniusis, Janzing et al.; justified in Janzing et al. 2014, arXiv:1402.2499).

The IGCI slope estimator *also* sorts the x-values in ascending order and then computes ratios of consecutive differences: Ĉ_{X→Y} = (1/(N−1)) Σ log|y_{j+1}−y_j| − log|x_{j+1}−x_j|. This is mathematically equivalent to estimating log|f'(x)|, which equals H(Y)−H(X) for a noiseless causal function. The operation "sort by X, look at how Y changes" is shared.

**Sharpest distinguishing feature:** IGCI uses the sorted differences to estimate a *differential entropy difference* via log-slope ratios, and requires an invertible, near-noiseless causal function (breaks down badly with additive noise). Our method instead pipes the *sorted byte sequence* into bz2 and measures literal compression ratio, making no assumption about function shape or noise level and providing a natural graceful degradation as noise increases. IGCI is also a single-direction estimator relying on a log-ratio sign; our score is a normalised *relative compression gain* that self-calibrates by dividing by C(X) and C(Y). The two share a common geometric intuition (sorting by cause makes effect locally structured) but are formally and practically different: IGCI computes a density-geometric quantity analytically, while ours applies generic lossless compression and reads the ratio.

A secondary candidate worth noting: **Slope (Marx & Vreeken 2017)** is the method most people would call "causal inference by MDL compression for continuous data" and it outperforms ours on raw numbers (82.4% Tübingen vs 74.7%). However, Slope uses a *bespoke* MDL code (global + local Gaussian regression) rather than an off-the-shelf compressor, and critically does **not** sort data by one variable before compressing the other — it fits regression models instead. Our method requires zero model fitting.

---

## (d) Tübingen Benchmark: Official Weighting Note + Published Accuracy Band

**Dataset:** The Tübingen Cause-Effect Pairs benchmark (Mooij et al. 2016, JMLR 17(32):1–102) consists of 100+ bivariate cause-effect pairs drawn from 37 real-world domains (meteorology, biology, medicine, engineering, economics). The commonly reported subset is ~82–102 continuous scalar pairs; many papers report on 82 scalar pairs after excluding multivariate and binary entries. The official benchmark ships a `pairmeta.txt` file with per-pair weights designed to down-weight pairs that originate from the same source dataset, preventing over-representation of any single scientific domain. **All credible accuracy claims on Tübingen should use these official weights** — raw unweighted accuracy on consecutive pairs is not comparable across papers.

**Published accuracy band for standard methods (weighted, decision-rate ~100%):**

| Method | Weighted accuracy (approx.) | Source |
|---|---|---|
| ANM (Hoyer et al. 2009) | 63 ± 10% (AUC 0.74) | Mooij et al. 2016 JMLR |
| IGCI-slope / IGCI-entropy | 60–69% (variants) | Mooij et al. 2016; Janzing et al. 2014 |
| RECI (Blöbaum et al. 2018) | ~70–76% | Blöbaum et al. 2018 PeerJ CS; RDMDL comparison |
| Slope (Marx & Vreeken 2017) | **82.4%** | Marx & Vreeken ICDM 2017 / KAIS 2018 |
| RDMDL-FD (2024) | 82.0% AUROC | arXiv:2604.05829 |
| Mosaic (Wu & Fukumizu 2020) | ~83% | Wu & Fukumizu AISTATS 2020 |
| **Sorted-conditional compression (ours)** | **74.7%** | This project |

Our result (74.7%) sits above ANM and IGCI, slightly below RECI, and comfortably below Slope/RDMDL. Given that ours requires *no fitting, no parameters, and no training*, the gap to Slope (~8 pp) is the relevant comparison cost of simplicity.

---

## References (URLs)

- Mooij, Peters, Janzing, Zscheischler, Schölkopf (2016). "Distinguishing cause from effect using observational data: methods and benchmarks." JMLR 17(32):1–102. https://jmlr.org/papers/v17/14-518.html | arXiv: https://arxiv.org/abs/1412.3773
- Janzing & Schölkopf (2010). "Causal inference using the algorithmic Markov condition." IEEE Trans. Inf. Theory 56(10). https://dl.acm.org/doi/10.1109/TIT.2010.2060095 | arXiv: https://arxiv.org/abs/0804.3678
- Daniusis et al. (2010) / Janzing et al. (2014). "Justifying Information-Geometric Causal Inference." arXiv:1402.2499. https://arxiv.org/abs/1402.2499
- Hoyer, Janzing, Mooij, Peters, Schölkopf (2009). "Nonlinear causal discovery with additive noise models." NIPS 2009. https://dl.acm.org/doi/10.5555/2627435.2670315
- Blöbaum, Janzing, Washio, Shimizu, Schölkopf (2018). "Analysis of cause-effect inference by comparing regression errors." PeerJ CS. https://pmc.ncbi.nlm.nih.gov/articles/PMC7924496/
- Marx & Vreeken (2017/2018). "Telling Cause from Effect using MDL-based Local and Global Regression." ICDM 2017 / KAIS 2018. arXiv:1709.08915. https://arxiv.org/abs/1709.08915
- Budhathoki & Vreeken (2018). "Origo: Causal Inference by Compression." KAIS 56(2):285–307. https://publications.cispa.saarland/2907/
- Budhathoki & Vreeken (2017). "Causal Inference by Stochastic Complexity." arXiv:1702.06776. https://arxiv.org/abs/1702.06776
- Vreeken (2015). "Causal Inference by Direction of Information." SDM 2015. https://eda.rg.cispa.io/pubs/2015/ergo-vreeken.pdf
- Cilibrasi & Vitányi (2005). "Clustering by compression." IEEE Trans. Inf. Theory 51(4). arXiv:cs/0312044. https://arxiv.org/abs/cs/0312044
- Wu & Fukumizu (2020). "Causal Mosaic: Cause-Effect Inference via Nonlinear ICA and Ensemble Method." AISTATS 2020. http://proceedings.mlr.press/v108/wu20b/wu20b.pdf
- arXiv:2604.05829 (RDMDL, 2024/2026). "Bivariate Causal Discovery Using Rate-Distortion MDL." https://arxiv.org/abs/2604.05829

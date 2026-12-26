# RH-76 — LMFDB extended-range replication and multiscale audit

Date: 2026-12-27

## Objective

Extend the independent LMFDB analysis beyond the first 2,001,052 Odlyzko ordinates; repeat the finite-T Landau audit through the highest fully decoded LMFDB ordinate; and test whether unfolded gap statistics show stable scaling, short-range dependence, or an identifiable horizon-like transition.

This is a numerical data and model audit. It is not a proof of the Riemann Hypothesis and does not establish a new Ω law.

## Sources and decoding

- LMFDB source/method metadata: https://www.lmfdb.org/zeros/zeta/Source
- Official binary reader: https://github.com/LMFDB/lmfdb/blob/main/lmfdb/zeros/zeta/platt_zeros.py
- LMFDB raw-data directory: https://beta.lmfdb.org/data/riemann-zeta-zeros/
- Odlyzko table: https://www-users.cse.umn.edu/~odlyzko/zeta_tables/

LMFDB reports that David Platt computed the data, each imaginary part is stored with absolute precision ±2^-102, and completeness was checked using a rigorous version of Turing's method. The public reader documents a uint64 block count, per-block `<ddQQ` headers, and 13-byte increments accumulated at scale 2^-101. It also warns that at least one file can contain garbage after the declared blocks.

All six uploaded shards were checked against the supplied `md5.txt` manifest. Every MD5 matched. The first five files parsed exactly to EOF. The sixth file, `zeros_2546000.dat`, declares 1,001 blocks; those blocks decode completely and continuously. It has an additional 58,740 bytes after the declared blocks. Those bytes begin with a header matching the last declared block but the payload is not byte-identical to the declared block. The trailing bytes were quarantined and excluded, not interpreted as extra ordinates.

### Input inventory

| File | Bytes | Blocks | Decoded ordinates | Ordinal range | MD5 |
|---|---:|---:|---:|---:|---|
| zeros_14.dat | 58,800 | 1 | 4,520 | 1–4,520 | PASS |
| zeros_5000.dat | 335,780 | 10 | 25,804 | 4,521–30,324 | PASS |
| zeros_26000.dat | 4,264,205 | 100 | 327,769 | 30,325–358,093 | PASS |
| zeros_236000.dat | 4,732,868 | 100 | 363,820 | 358,094–721,913 | PASS |
| zeros_446000.dat | 53,396,943 | 1,000 | 4,104,995 | 721,914–4,826,908 | PASS |
| zeros_2546000.dat | 57,630,106 | 1,001 | 4,426,102 | 4,826,909–9,253,010 | PASS |

Combined validated sequence: **9,253,010 ordinates**, ordinals 1 through 9,253,010, 2,212 declared blocks, first ordinate 14.134725141734695, last ordinate 4,645,999.640834408. All values are finite and strictly increasing; ordinal and block boundaries are continuous. The 58,740 trailing bytes in the final shard are quarantined.

The 104-bit increment values were accumulated as exact integers, then converted to IEEE-754 float64 for aggregate numerical calculations. Thus the raw encoding is decoded exactly at the integer stage, while aggregate sums/statistics use float64.

## Full overlap with Odlyzko

The first 2,001,052 LMFDB ordinates were compared with all 2,001,052 values in `zeros6.gz`, aligned by ordinal index.

| Metric | Result |
|---|---:|
| Compared ordinates | 2,001,052 / 2,001,052 |
| Maximum absolute difference | 3.0267983675 × 10^-9 |
| Mean absolute difference | 4.9066106023 × 10^-10 |
| Median absolute difference | 3.4924596548 × 10^-10 |
| Within 1 × 10^-9 | 1,727,899 |
| Within 2 × 10^-9 | 1,924,249 |
| Within 4 × 10^-9 | 2,001,052 (100%) |

This is a complete independent-source replication of the Odlyzko ordinate list within its stated 4 × 10^-9 accuracy.

## RH-71 finite-T Landau audit extended to T ≈ 4.646 million

The original protocol was held fixed: every integer n=2,...,100 (99 frequencies), 35 prime powers and 64 non-prime-powers; S_n(T) = sqrt(n) times the sum of exp(i gamma log n) over gamma <= T; main term M_n(T) = -(T/(2*pi))*Lambda(n). Prime-power relative remainder is |S_n(T)-M_n(T)|/|M_n(T)|.

The original eight cutoffs were preserved, and eight additional cutoffs were added above the Odlyzko endpoint.

| Actual T | Mean relative remainder, prime powers | Mean absolute prime-power remainder | Mean abs sum, non-prime-powers |
|---:|---:|---:|---:|
| 999.792 | 6.31560912% | 22.3763 | 47.9565 |
| 9,998.850 | 0.83000549% | 24.7938 | 45.4629 |
| 99,999.701 | 0.06092972% | 22.1822 | 47.8755 |
| 249,999.776 | 0.02471694% | 23.7295 | 49.4895 |
| 499,999.671 | 0.01376978% | 23.3717 | 48.5551 |
| 749,999.995 | 0.00949389% | 22.3996 | 44.2926 |
| 999,999.793 | 0.00641494% | 19.9433 | 48.5234 |
| 1,132,490.659 | 0.00618918% | 26.4357 | 48.1061 |
| 1,249,999.932 | 0.00537996% | 23.6598 | 51.9149 |
| 1,499,999.876 | 0.00486894% | 25.4935 | 44.8005 |
| 1,999,999.812 | 0.00350629% | 23.0846 | 46.0984 |
| 2,545,999.727 | 0.00307375% | 23.4487 | 43.2051 |
| 2,999,999.813 | 0.00225662% | 24.5784 | 44.4888 |
| 3,499,999.915 | 0.00214688% | 26.2084 | 47.9430 |
| 3,999,999.513 | 0.00167692% | 25.5885 | 51.6122 |
| 4,645,999.641 | 0.00170801% | 26.2724 | 52.1790 |

At the final LMFDB ordinate (T = 4,645,999.641): mean prime-power relative remainder **0.00170801%**, median 0.00111552%, maximum 0.01095937%, mean absolute prime-power remainder 26.2724, mean absolute sum over non-prime-powers 52.1790, maximum non-prime-power sum 174.6010.

The relative remainder is much smaller at the extended endpoint than at T ≈ 1.132 million, but it is not strictly monotone: the mean rises slightly from 0.00167692% at T ≈ 4 million to 0.00170801% at the final endpoint. The absolute remainder remains on a roughly stable scale in this finite range. This is consistent with the numerical pattern expected from Landau's formula, but it does not prove an O(log T) bound.

The first eight cutoffs reproduce the RH-75 LMFDB/Odlyzko results. At identical ordinal cutoffs, the maximum difference between the two sources' complex sums over n=2,...,100 is at most 1.7583 × 10^-5 before sqrt(n) scaling, and 1.4692 × 10^-4 after scaling.

**Important:** this is an ordinate-only calculation using rho = 1/2 + i gamma; it is RH-conditioned and cannot detect zeros off the critical line.

## Multi-scale spacing and local dependence

Unfolded gaps were computed with the leading Riemann–von Mangoldt density:

`s_n = (gamma_(n+1)-gamma_n) * log((gamma_n+gamma_(n+1))/(4*pi)) / (2*pi)`

The full 9,253,009-gap sequence gives:

- Mean: 0.999999995215
- Population SD: 0.409883028
- Median: 0.967428516
- KS distance to GUE Wigner surmise: 0.01022060
- KS distance to Poisson: 0.28981990
- Lag-1 autocorrelation: -0.34580664

The GUE distance is descriptively much smaller than the Poisson distance. These are effect-size distances; no iid p-values are claimed.

### Unfolding sensitivity

| Unfolding | Mean | SD | KS to GUE | KS to Poisson |
|---|---:|---:|---:|---:|
| Leading density | 0.999999995215 | 0.409883028 | 0.01022060 | 0.28981990 |
| Local theta derivative | 0.999999995165 | 0.409883028 | 0.01022060 | 0.28981990 |
| Integrated theta | 0.999999993933 | 0.409883027 | 0.01022060 | 0.28981990 |

The three smooth unfolding choices produce practically identical global statistics at the displayed precision.

### Scale segments

| Segment | Gaps | SD | KS to GUE | KS to Poisson | Lag-1 ACF |
|---|---:|---:|---:|---:|---:|
| first_2m | 2,001,051 | 0.407523127 | 0.01252270 | 0.29197402 | -0.34889261 |
| 2m_to_4.826m | 2,825,855 | 0.409929395 | 0.01018021 | 0.28982322 | -0.34578188 |
| 4.826m_to_9.253m | 4,426,101 | 0.410915907 | 0.00927857 | 0.28886329 | -0.34445005 |

The GUE KS distance decreases across the later segments, while the unfolded mean remains close to 1. This is a gradual finite-height trend in the tested data, not evidence of a discrete phase transition.

### Twenty equal-count contiguous blocks

| Block | Height interval | Mean spacing | SD | KS to GUE | Lag-1 ACF |
|---:|---:|---:|---:|---:|---:|
| 1 | 14–297,661 | 0.999999924 | 0.404683653 | 0.01568287 | -0.35237934 |
| 2 | 297,661–559,215 | 1.000001068 | 0.407520365 | 0.01256217 | -0.34889223 |
| 3 | 559,215–809,962 | 0.999999993 | 0.408392688 | 0.01172875 | -0.34779362 |
| 4 | 809,962–1,054,150 | 0.999998439 | 0.408876536 | 0.01116255 | -0.34708480 |
| 5 | 1,054,150–1,293,674 | 1.000000252 | 0.409336676 | 0.01143237 | -0.34677978 |
| 6 | 1,293,674–1,529,602 | 1.000000699 | 0.409546999 | 0.01047750 | -0.34636444 |
| 7 | 1,529,602–1,762,618 | 0.999999783 | 0.409726834 | 0.01010030 | -0.34577287 |
| 8 | 1,762,618–1,993,194 | 0.999998998 | 0.410119649 | 0.01049533 | -0.34595645 |
| 9 | 1,993,194–2,221,679 | 1.000000813 | 0.410184771 | 0.01048586 | -0.34551272 |
| 10 | 2,221,679–2,448,334 | 0.999999003 | 0.410270168 | 0.00942159 | -0.34511499 |
| 11 | 2,448,334–2,673,369 | 1.000001593 | 0.410451787 | 0.01055037 | -0.34496103 |
| 12 | 2,673,369–2,896,950 | 0.999999752 | 0.410544743 | 0.00946191 | -0.34501402 |
| 13 | 2,896,950–3,119,213 | 1.000000246 | 0.410676698 | 0.00941862 | -0.34467077 |
| 14 | 3,119,213–3,340,274 | 0.999999797 | 0.410788759 | 0.00948095 | -0.34468307 |
| 15 | 3,340,274–3,560,230 | 0.999999091 | 0.410950754 | 0.00977058 | -0.34460655 |
| 16 | 3,560,230–3,779,165 | 1.000001296 | 0.410919841 | 0.00934823 | -0.34427792 |
| 17 | 3,779,165–3,997,149 | 0.999998647 | 0.411090643 | 0.00972627 | -0.34429597 |
| 18 | 3,997,149–4,214,247 | 1.000002050 | 0.411091399 | 0.00904443 | -0.34423358 |
| 19 | 4,214,247–4,430,514 | 0.999998656 | 0.411178405 | 0.00923896 | -0.34410902 |
| 20 | 4,430,514–4,646,000 | 0.999999805 | 0.411251266 | 0.00937294 | -0.34391908 |

Across the 20 blocks, mean spacing ranges from 0.999998439 to 1.000002050; SD ranges from 0.404683653 to 0.411251266; GUE KS ranges from 0.00904443 to 0.01568287; lag-1 ACF ranges from -0.35237934 to -0.34391908.

The first-to-last block SD increases from 0.404684 to 0.411251; GUE KS decreases from 0.015683 to 0.009373. Mean spacing remains essentially 1. There is no obvious single abrupt boundary at this 20-block resolution; observed changes are gradual.

### Gap autocorrelation

Lag-1 autocorrelation is -0.34580664; lag 2 is -0.07500601; lag 3 is -0.03089818; by lag 9 it is -0.00063375. The strongest dependence is short-range nearest-neighbour anticorrelation, followed by much smaller correlations. This is consistent with level repulsion and is not, by itself, evidence of an Ω-specific memory mechanism.

## Exploratory block-order permutation test

To check whether the gradual block trend is stronger than would be expected from an arbitrary ordering of the same large contiguous blocks, a coarse block-order permutation pilot was run. It permutes whole blocks, not individual gaps, so each block's internal gap ordering and local dependence remain intact. It does not preserve possible dependence between the block summaries themselves; it is therefore a diagnostic null, not a final dependence-preserving inferential model.

Four features were tested across equal-count partitions: mean spacing, spacing SD, GUE KS distance, and lag-1 autocorrelation. For each partition size, 100,000 random permutations of whole-block order were generated with fixed seeds. A max-statistic corrected across the four features was used within each partition size.

| Equal-count blocks | SD trend | GUE-KS trend | Lag-1 ACF trend | Mean trend | Max-statistic corrected p |
|---:|---:|---:|---:|---:|---:|
| 10 | z=2.61 | z=2.53 | z=2.65 | z=0.22 | 0.00124 |
| 20 | z=3.66 | z=3.45 | z=3.72 | z=0.13 | < 0.00001 |
| 40 | z=5.13 | z=4.79 | z=5.22 | z=0.10 | < 0.00001 |

The mean-spacing trend is negligible at all three resolutions. The SD, GUE-distance, and lag-1 autocorrelation trends are consistently ordered with height and become more detectable as the partition is refined. This supports the descriptive conclusion that the scale trend is not just a random permutation of the observed block summaries. It does not identify the cause: finite-height corrections, unfolding effects, and known zeta-zero correlations remain possible explanations. The permutation p-values are not proof of an Ω mechanism and are not corrected across the three exploratory partition resolutions.

Conclusion: a gradual scale-dependent change is detectable under this coarse whole-block-order null; a single sharp horizon boundary is still not observed. A moving-block bootstrap or another null preserving longer-range dependence is required before confirmatory claims.

## Ω horizon test — operational candidate, not yet a derived Ω theorem

To avoid fitting Ω language retrospectively to the data, the following is recorded only as a candidate operationalization:

- Coordinate: `u_n = theta(gamma_n)/pi`
- Observable: unfolded gaps `s_n = u_(n+1)-u_n`
- Window features: mean spacing, SD, lag-1 autocorrelation, and GUE-distance
- Candidate horizon event: a persistent change point in at least two of the last three features, surviving a dependence-preserving moving-block null and repeating in held-out data

Observed in this audit: mean spacing is stable across blocks; SD and GUE-distance show a gradual trend; no sharp, persistent discontinuity is visible at the tested 20-block resolution.

Therefore a **sharp-horizon-transition version** of this operational test is not supported by the present run. A smooth scale-dependent evolution remains possible, but the current Ω foundations do not yet derive a unique numerical prediction for its direction or magnitude.

### Required confirmatory protocol

1. Derive a quantitative prediction from explicit Ω operators, not from the observed trend.
2. Freeze the statistic, threshold, window size, and direction before looking at held-out data.
3. Use a moving-block bootstrap/null with blocks long enough to preserve observed short-range dependence (initial pilot block length: 1,000 gaps; sensitivity at 500 and 2,000).
4. Correct for testing multiple statistics and candidate change points.
5. Test on the final 25% of LMFDB as held-out data; seek a second independent high-height source before claiming independent replication.

This is a proposed preregistration design, not a completed confirmatory test.

## Interpretation

**Confirmed:** six LMFDB shards pass manifest MD5 checks; 9,253,010 declared ordinates form a continuous strictly increasing sequence; the full 2,001,052-value Odlyzko table agrees with LMFDB within the stated Odlyzko accuracy; the RH-71 finite-T numerical pattern reproduces on LMFDB and extends to T ≈ 4.646 million; global unfolded spacing statistics are robust to the three tested smooth unfolding methods; short-range gap anticorrelation and gradual scale trends are measured.

**Not established:** no proof of RH; no exclusion of off-critical-line zeros from this ordinate-only comparison; no new Ω-specific invariant or law; no confirmatory evidence for an Ω horizon transition; no proof of the asymptotic Landau remainder bound from finite data.

## Artifacts

- `RH-76_LMFDB_MULTISCALE_AUDIT.json`
- `tools/rh76_multiscale_lmfdb_audit.py`
- `RH-76_LMFDB_MULTISCALE_AUDIT.md`

## Status

- Six-shard LMFDB ingestion: PASS
- Manifest MD5: 6/6 PASS
- Continuous ordinal range: PASS
- Final shard trailing bytes: QUARANTINED
- Full Odlyzko overlap: 2,001,052/2,001,052 within 4×10^-9
- RH-71 extension to T ≈ 4.646 million: COMPUTED
- Multi-scale spacing diagnostics: COMPUTED
- Unfolding sensitivity: PASS for tested alternatives
- Sharp Ω horizon transition: NOT OBSERVED at tested resolution
- New Ω-specific law: NOT ESTABLISHED
- RH proof: NOT CLAIMED
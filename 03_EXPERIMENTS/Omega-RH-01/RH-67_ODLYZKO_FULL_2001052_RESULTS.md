# Ω-RH-67 — Full Odlyzko zeros6 dataset analysis

Date: 2026-12-27  
Track: Ω-RH-01  
Status: FULL DATASET INGESTED AND COMPUTED / INTERPRETATION LIMITED  
No proof of RH is claimed.

## 1. Input and integrity

Source: Andrew Odlyzko, official zeros table  
https://www-users.cse.umn.edu/~odlyzko/zeta_tables/  
Dataset: https://www-users.cse.umn.edu/~odlyzko/zeta_tables/zeros6.gz

Uploaded input: `zeros6.gz`  
Compressed size: 14,369,780 bytes  
SHA-256: `6acacb4707c429bf368f32823a8eef0e0737b6318d3e144c78975a4986d155da`  
Decompressed size: 36,018,936 bytes

The gzip stream decompressed successfully. The parser found exactly 2,001,052 numeric ordinates. All values were finite and positive; the sequence was strictly increasing. The first ordinates match the known initial table values (14.134725142, 21.022039639, 25.010857580, ...).

The file's hash is recorded as the hash of the uploaded compressed artifact. This is not asserted to be a publisher-provided checksum.

## 2. Method

Adjacent ordinates were differenced. Each gap was unfolded using the leading Riemann-von Mangoldt density at its midpoint:

`s_n = (gamma_(n+1)-gamma_n) * log(((gamma_n+gamma_(n+1))/2)/(2*pi)) / (2*pi)`.

The analysis reports moments, quantiles, Kolmogorov–Smirnov distances against:
- Poisson spacing CDF: `1-exp(-s)`;
- GUE Wigner-surmise CDF: `erf(2s/sqrt(pi)) - (4s/pi) exp(-4s^2/pi)`.

It also computes lag-1..20 autocorrelation, 20 contiguous blocks, and exploratory prime-phase probes on every 100th ordinate for p=2,3,5,7,11,13,17,19.

The analyzer logic was retrieved from the committed `tools/analyze_odlyzko.py` and run locally against the uploaded full dataset. Full-count enforcement was enabled.

## 3. Main spacing results

- Ordinates: 2,001,052
- Adjacent gaps: 2,001,051
- First ordinate: 14.134725142
- Last ordinate: 1,132,490.65871441
- Unfolded spacing mean: 0.9999999696
- Population standard deviation: 0.4075231273
- Minimum unfolded spacing: 0.0054467830
- Maximum unfolded spacing: 3.3034734266

Quantiles:
- 1%: 0.2239307392
- 5%: 0.3884072390
- 25%: 0.7043535750
- Median: 0.9673908413
- 75%: 1.2588669452
- 95%: 1.7241964145
- 99%: 2.0781800955

Descriptive KS distances over the complete unfolded-spacing sample:
- GUE Wigner surmise: 0.0125227029
- Poisson: 0.2919740203

The empirical nearest-neighbour spacing distribution is much closer, by this descriptive distance, to the GUE Wigner surmise than to the Poisson model. This is a consistency check with the established random-matrix picture, not a proof of RH and not a new Ω result.

## 4. Dependence

Lag-1..20 autocorrelations:
- lag 1: -0.3488927828
- lag 2: -0.0747184330
- lag 3: -0.0332278124
- lag 4: -0.0230977414
- lag 5: -0.0170148608
- lag 6: -0.0141996322
- lag 7: -0.0098447837
- lag 8: -0.0018338791
- lag 9: -0.0016956500
- lag 10: -0.0081448625
- lag 11: -0.0039302753
- lag 12: 0.0088574748
- lag 13: 0.0155957351
- lag 14: 0.0090885434
- lag 15: 0.0011233794
- lag 16: -0.0044190421
- lag 17: -0.0045983206
- lag 18: 0.0080921345
- lag 19: 0.0200230621
- lag 20: 0.0180005579

The strongest short-range dependence is negative at lag 1, consistent with level repulsion in the spacing sequence. Dependence means ordinary independent-sample KS p-values would not be valid here; only KS distances are reported.

## 5. Twenty-block stability

The full sequence was divided into 20 contiguous blocks by the analyzer's fixed integer boundaries. Across blocks:
- spacing means ranged from 0.9999890040 to 1.0000091185;
- population SD ranged from 0.4009560709 to 0.4094393701;
- GUE Wigner KS distances ranged from 0.0109435087 to 0.0192591854;
- Poisson KS distances ranged from 0.2898175912 to 0.2981896762.

This indicates stable broad descriptive behaviour across the selected contiguous blocks under this unfolding. It does not establish robustness to alternative unfolding choices or independent replication.

## 6. Exploratory prime-phase probes

The analyzer sampled every 100th ordinate (20,011 values) and examined `gamma_n log(p) mod 2*pi`. Resultant lengths:
- p=2: 0.04164950
- p=3: 0.05808418
- p=5: 0.06290534
- p=7: 0.06620202
- p=11: 0.05737672
- p=13: 0.06995281
- p=17: 0.05824708
- p=19: 0.06477177

The script also emits naive Rayleigh approximations, but their nominal small p-values are NOT inferential evidence: the sampled phases are derived from a deterministic, dependent zero sequence; the probes involve multiple primes; and no preregistered null, shuffled/phase-randomized controls, dependence-aware calibration, or independent holdout was applied. Therefore this phase result remains exploratory and cannot be called a discovered prime-phase law or Ω invariant.

## 7. Limitations and next tests

1. Leading-density unfolding is an approximation and does not remove all finite-height corrections. Repeat under alternative local/smoothed unfolding methods.
2. Compare blockwise results under multiple unfolding windows and report sensitivity.
3. Use dependence-aware null simulations and block bootstrap/permutation methods where justified; do not use naive iid KS p-values.
4. For prime phases, preregister exact statistics and controls, correct for multiple comparisons, and test on a held-out range of zeros.
5. Compare with independent implementations and independently acquired data.
6. Keep all Ω mappings as hypotheses until they produce a precise statistic with out-of-sample predictive value beyond standard zeta/random-matrix theory.

## 8. Status

DATASET INGESTION: PASS  
GZIP DECOMPRESSION: PASS  
COUNT / FINITENESS / POSITIVITY / ORDER: PASS  
FULL 2,001,052-ORDINATE ANALYSIS: PASS  
GUE VS POISSON DESCRIPTIVE COMPARISON: COMPUTED  
BLOCK STABILITY: COMPUTED  
PRIME-PHASE PROBES: EXPLORATORY ONLY  
Ω-SPECIFIC NEW LAW: NOT ESTABLISHED  
RH PROOF: NOT CLAIMED

Integrity:
- Numerical fit is not a theorem.
- GUE-like statistics are not proof that every non-trivial zero lies on the critical line.
- A statistical pattern is not an Ω mechanism until it is defined, controlled, replicated, and shown to add explanatory power.

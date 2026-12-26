# Ω-RH-69 — Pilot block-permutation stress test for prime phases

Date: 2026-12-27  
Track: Ω-RH-01  
Status: EXPLORATORY NULL-MODEL PILOT / NOT INFERENTIAL  
No Ω law or RH proof is claimed.

## 1. Question

The RH-68 audit found nonzero resultants for
`exp(i * gamma_n * log(p))`
and a declining resultant across contiguous blocks. This pilot asks whether the observed resultant is sensitive to the ordering of adjacent gaps, while preserving local gap multisets and block totals.

## 2. Surrogate construction

- Start from the full 2,001,052 ordinates.
- Form the 2,001,051 adjacent gaps.
- Partition gaps into consecutive blocks of 1,000.
- Independently permute gap order within each block.
- Because each block's multiset is unchanged, its total gap sum is unchanged and the surrogate ordinates rejoin the original sequence at block boundaries.
- Reconstruct surrogate ordinates from the original first ordinate.
- Calculate the circular resultant length of `gamma_n log(p) mod 2*pi` for p=2,3,5,7.
- Use NumPy RNG seed 20261227 and 40 surrogate replicates.

This preserves each local block's gap histogram and exact block sum, but destroys within-block ordering and local gap correlations. It is only a stress-test null, not a validated probabilistic model for zeta zeros.

## 3. Pilot results

| p | Observed resultant | Surrogate mean | Surrogate SD | Surrogate max |
|---:|---:|---:|---:|---:|
| 2 | 0.044148 | 0.000249 | 0.000120 | 0.000601 |
| 3 | 0.057132 | 0.000258 | 0.000133 | 0.000594 |
| 5 | 0.064831 | 0.000271 | 0.000169 | 0.000806 |
| 7 | 0.066248 | 0.000249 | 0.000110 | 0.000554 |

None of the 40 surrogate resultants reached the observed value. The plus-one empirical upper-tail estimate is therefore 1/41 = 0.02439 for each prime, which is merely the resolution floor of this small pilot.

## 4. Why this is not evidence of a prime-specific law

The result shows that the phase resultant is highly sensitive to the ordering of gaps under this particular block-permutation operation. It does NOT show that the observed phase structure is prime-specific or non-random in a mathematically relevant null sense.

The surrogate destroys within-block correlations and replaces the actual smooth progression of ordinates by a locally randomized cumulative path. That changes precisely the temporal structure that can drive `gamma_n log(p)` phases. Thus the null is too crude for inferential claims.

No p-value is reported as valid evidence. The 40-replicate empirical tail estimate is not corrected for multiple primes and is not an independent validation.

## 5. Required next null design

A defensible phase test must preserve, or explicitly model:
1. the smooth Riemann-von Mangoldt trend in ordinate locations;
2. the observed local spacing distribution;
3. relevant short- and medium-range dependence;
4. the blockwise drift seen in RH-68.

Then preregister the statistic, prime set, block sizes, simulation count, correction method, and held-out range before examining the confirmatory results.

## 6. Status

BLOCK-PERMUTATION PILOT: EXECUTED  
OBSERVED RESULTANT EXCEEDS THIS PILOT SURROGATE RANGE: YES  
VALID PRIME-PHASE SIGNIFICANCE: NOT ESTABLISHED  
Ω-SPECIFIC LAW: NOT ESTABLISHED  
RH PROOF: NOT CLAIMED

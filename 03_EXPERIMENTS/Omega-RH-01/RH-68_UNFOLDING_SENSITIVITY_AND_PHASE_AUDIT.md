# Ω-RH-68 — Unfolding sensitivity and phase-probe audit

Date: 2026-12-27  
Track: Ω-RH-01  
Status: SECONDARY NUMERICAL AUDIT COMPLETED  
No RH proof or Ω-specific law is claimed.

## 1. Input

Reused the exact uploaded `zeros6.gz` artifact from RH-67:
- 2,001,052 ordinates
- compressed SHA-256: `6acacb4707c429bf368f32823a8eef0e0737b6318d3e144c78975a4986d155da`

No new data source was substituted.

## 2. Three unfolding definitions compared

The original analysis used the leading Riemann-von Mangoldt density:

`s_n = (gamma_(n+1)-gamma_n) * log(T_mid/(2*pi))/(2*pi)`.

Two alternatives were independently computed with SciPy's complex log-gamma and digamma functions:

A. Local smooth density:
`s_n = gap * theta'(T_mid)/pi`,
where
`theta(T) = Im log Gamma(1/4+iT/2) - (T/2)log(pi)`
and
`theta'(T) = (1/2) Re psi(1/4+iT/2) - (1/2)log(pi)`.

B. Integrated smooth counting increment:
`s_n = (theta(gamma_(n+1))-theta(gamma_n))/pi`.

These are alternative smooth unfoldings of the same ordinates, not new zero computations.

## 3. Global comparison

| Metric | Leading density | theta' local density | Integrated theta |
|---|---:|---:|---:|
| Mean | 0.999999969560 | 0.999999969329 | 0.999999963632 |
| Population SD | 0.407523127305 | 0.407523127252 | 0.407523125248 |
| KS to GUE Wigner | 0.012522702871 | 0.012522702871 | 0.012522702840 |
| KS to Poisson | 0.291974020270 | 0.291974020270 | 0.291974020466 |

The maximum absolute per-gap difference was:
- leading vs theta' local: 0.0001478929;
- leading vs integrated theta: 0.0072473736.

The large-sample global distribution is effectively unchanged at the displayed precision. The maximum local difference is larger than the typical difference, so local tail observations should still be checked if a future claim depends on individual extreme gaps.

## 4. Twenty-block stability under integrated theta

Across the same 20 contiguous blocks:
- mean spacing range: 0.99998900–1.00000900;
- population SD range: 0.40095603–0.40943937;
- GUE Wigner KS range: 0.01094351–0.01925919;
- Poisson KS range: 0.28981759–0.29818968.

The broad blockwise conclusion is stable under this alternative unfolding.

## 5. Prime-phase audit: remove stride ambiguity

The previous exploratory phase calculation sampled every 100th ordinate. This audit computed the same phase resultant on:
- every ordinate (2,001,052 values);
- strides 2, 5, 10, 20, 50, 100, 200, 500 and 1,000.

For every prime p in {2,3,5,7,11,13,17,19}, the resultant lengths remained in a similar range across sampling strides. Using every ordinate, the resultants were:

| p | Resultant length |
|---:|---:|
| 2 | 0.04415 |
| 3 | 0.05713 |
| 5 | 0.06483 |
| 7 | 0.06625 |
| 11 | 0.06512 |
| 13 | 0.06408 |
| 17 | 0.06189 |
| 19 | 0.06084 |

A contiguous 20-block audit showed that these resultants decrease from the first to the last block:
- p=2: 0.05844 to 0.04062;
- p=3: 0.07562 to 0.05253;
- p=5: 0.08581 to 0.05958;
- p=7: 0.08768 to 0.06092;
- p=11: 0.08619 to 0.05984;
- p=13: 0.08481 to 0.05888;
- p=17: 0.08192 to 0.05690;
- p=19: 0.08052 to 0.05592.

This reveals finite-range/block dependence in the phase statistic. The nonzero resultant is not, by itself, evidence of a prime-specific law. A valid inferential test still requires a preregistered statistic, a null model preserving relevant smooth trend and dependence, multiple-testing control, and a held-out range. The naive iid Rayleigh p-values remain non-inferential and are not used.

## 6. Interpretation

1. The GUE-vs-Poisson descriptive conclusion is robust to the two tested smooth-theta unfoldings.
2. The broad 20-block stability conclusion is also robust to that change.
3. The prime-phase probe has a systematic block trend and must not be promoted to an Ω invariant.
4. These results are statistical properties of the supplied zero ordinates. They do not establish that every non-trivial zero lies on the critical line.
5. No new Ω-specific law is established.

## 7. Next falsification gate

Before interpreting phase structure:
- define a smooth-trend-preserving null for `gamma_n log(p) mod 2*pi`;
- preregister the statistic and prime set;
- correct for multiple comparisons;
- test on a held-out ordinate interval;
- compare with independent code.

Status:
UNFOLDING SENSITIVITY: PASS FOR GLOBAL DESCRIPTIVE CONCLUSION  
BLOCK ROBUSTNESS: PASS FOR THE TESTED ALTERNATIVE  
PHASE-PROBE INTERPRETATION: OPEN / NOT ESTABLISHED  
Ω-SPECIFIC LAW: NOT ESTABLISHED  
RH PROOF: NOT CLAIMED

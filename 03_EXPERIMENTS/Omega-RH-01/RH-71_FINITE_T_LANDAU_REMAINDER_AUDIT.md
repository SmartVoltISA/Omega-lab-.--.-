# Ω-RH-71 — Finite-T Landau remainder and independent implementation audit

Date: 2026-12-27  
Track: Ω-RH-01  
Status: FINITE-RANGE COMPUTATION AND INDEPENDENT NUMERICAL CHECK COMPLETED  
No RH proof and no new Ω-specific law are claimed.

## 1. Mathematical target

For fixed x>1, Landau's formula states:
`sum_{0<gamma<=T} x^rho = -(T/(2*pi))*Lambda(x) + O(log T)`,
where `rho=beta+i*gamma` ranges over non-trivial zeros and `Lambda(x)=log(p)` for `x=p^k`, otherwise zero.

References:
- S. M. Gonek, “A Formula of Landau and Mean Values of ζ(s)”: https://www.sas.rochester.edu/mth/people/faculty/gonek-steve/assets/pdf/8-landau-form.pdf
- MathWorld, Landau's Formula: https://mathworld.wolfram.com/LandausFormula.html
- Gonek's uniform refinement and finite-T discussion: same paper, Theorem 1.

Important limitation: the supplied file contains ordinates `gamma`, not the real parts `beta`. The computation therefore evaluates `x^(1/2+i*gamma)`, which is the RH-conditioned form of `x^rho`. It is not a test that can detect off-critical-line zeros, and it cannot prove RH.

## 2. Data and cutoffs

Input: same uploaded `zeros6.gz` archive.
- Count: 2,001,052 ordinates
- First ordinate: 14.134725142
- Last ordinate: 1,132,490.658714411
- Compressed SHA-256: `6acacb4707c429bf368f32823a8eef0e0737b6318d3e144c78975a4986d155da`

The analysis used every ordinate up to each actual cutoff (the last included ordinate), not a sampled subset. Frequencies n=2,...,100 were tested: 35 prime powers and 64 other integers.

For each n and cutoff T:
`S_n(T)=sqrt(n)*sum_{gamma_j<=T} exp(i*gamma_j*log(n))`
and
`M_n(T)=-(T/(2*pi))*Lambda(n)`.

The measured remainder is `|S_n(T)-M_n(T)|`.

## 3. Dependence on cutoff T

| Actual T | Zeros | Mean relative remainder, prime powers | Median | Maximum |
|---:|---:|---:|---:|---:|
| 999.792 | 649 | 6.3156% | 3.8911% | 32.5953% |
| 9,998.850 | 10,142 | 0.8300% | 0.3720% | 5.7975% |
| 99,999.701 | 138,069 | 0.06093% | 0.04309% | 0.26501% |
| 249,999.776 | 381,628 | 0.02472% | 0.01454% | 0.16465% |
| 499,999.671 | 818,415 | 0.01377% | 0.00708% | 0.07828% |
| 749,999.995 | 1,276,020 | 0.00949% | 0.00460% | 0.05998% |
| 999,999.793 | 1,747,146 | 0.00641% | 0.00338% | 0.04771% |
| 1,132,490.659 | 2,001,052 | 0.00619% | 0.00420% | 0.03865% |

The relative discrepancy decreases strongly as T increases because the prime-power main term is proportional to T while the fixed-x Landau remainder is O(log T). The observed values are consistent with this asymptotic pattern over the tested range. A finite list of cutoffs does not prove the asymptotic estimate.

Across the 35 prime powers at the final cutoff:
- mean absolute remainder: 26.4357;
- mean absolute remainder divided by log(T): 1.8964;
- maximum relative remainder: 0.03865%, attained at n=64.

The remainder is not monotone in T. It oscillates, as expected for a complex exponential sum.

## 4. Non-prime-power controls

For the 64 integers that are not prime powers, the Landau main term is zero. At the final cutoff:
- mean `|S_n(T)|`: 48.1061;
- maximum `|S_n(T)|`: 179.9356.

Across cutoffs from about 1,000 to 1,132,491, the mean non-prime-power magnitude remained roughly between 44 and 49, rather than growing proportionally to T. This is compatible with the fixed-n `O(log T)` scale, but the implicit constant depends on n and the finite numerical range is not a proof of the bound.

The largest observed non-prime-power magnitude at the final cutoff is n=100. This is not a contradiction: Landau's fixed-x theorem is non-uniform in x, and its implied constant can depend strongly on x, especially near prime powers.

## 5. Selected final-cutoff checks

At T=1,132,490.658714411:

| n | Type | |S_n(T)| | Absolute remainder |
|---:|---|---:|---:|
| 2 | prime power | 124,934.9010 | 3.3232 |
| 3 | prime power | 198,015.0900 | 2.3757 |
| 4 | prime power | 124,934.2042 | 0.6550 |
| 5 | prime power | 290,085.1973 | 3.5161 |
| 6 | not a prime power | 6.4018 | 6.4018 |
| 7 | prime power | 350,733.9710 | 0.6536 |
| 10 | not a prime power | 10.2755 | 10.2755 |
| 30 | not a prime power | 30.1898 | 30.1898 |
| 64 | prime power | 124,894.5958 | 48.2919 |
| 100 | not a prime power | 179.9356 | 179.9356 |

## 6. Independent numerical implementation

The full final-cutoff sums for n={2,3,4,5,6,7,10,30,64,100} were recomputed using a separate C++17 implementation:
- NumPy implementation: complex128 vectorized summation;
- independent implementation: C++ long-double trigonometric evaluation and accumulation.

Both consumed all 2,001,052 ordinates. The magnitudes agreed to the displayed precision; the largest absolute component discrepancy among these selected values was about 0.0032 for n=64, negligible relative to a sum magnitude of about 124,895. This is a cross-implementation check on the same input, not independent dataset replication.

Artifacts:
- `tools/landau_finite_t_audit.py`
- `tools/landau_independent_check.cpp`

## 7. What the experiment supports

SUPPORTED:
1. For the supplied ordinate list, the RH-conditioned exponential sums show the prime-power main term predicted by Landau's formula.
2. The relative remainder across prime powers decreases strongly with T in the tested finite range.
3. Non-prime-power sums do not show linear-in-T growth in this finite range.
4. A separate C++ long-double implementation reproduces selected final sums.

NOT SUPPORTED:
1. A proof of Landau's theorem (which is already a classical theorem).
2. A proof of RH or evidence that all zeros lie on the critical line.
3. A new Ω-specific law.
4. Independent data replication.

## 8. Next gate

Acquire a genuinely independent ordinate dataset or compute an independent zero segment, then repeat the same predeclared n-range and T-cutoff analysis. In parallel, derive the precise finite-T endpoint and truncation conventions from Gonek's theorem before attempting any sharper remainder claim.

Integrity:
FINITE NUMERICAL AGREEMENT ≠ ASYMPTOTIC PROOF.
ORDINATES-ONLY SUM ≠ FULL ZERO SUM IF OFF-LINE ZEROS EXIST.
KNOWN LANDAU FORMULA ≠ NEW Ω LAW.

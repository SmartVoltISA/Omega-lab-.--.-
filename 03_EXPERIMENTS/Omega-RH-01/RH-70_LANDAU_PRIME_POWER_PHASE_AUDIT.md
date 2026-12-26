# Ω-RH-70 — Prime-power phase signature and Landau formula audit

Date: 2026-12-27  
Track: Ω-RH-01  
Status: NUMERICAL SIGNATURE MATCHES A CLASSICAL EXPLICIT FORMULA  
No RH proof and no new Ω-specific law are claimed.

## 1. Question

The earlier phase probe used
`z_n(x) = exp(i * gamma_n * log(x))`.
The nonzero resultant for prime frequencies could have been misread as an unexplained phase effect. The next step was to test all integer frequencies from 2 through 100 and compare them with the von Mangoldt function.

This is a more discriminating control than the previous within-block gap permutation.

## 2. Input and integrity

Reused the exact uploaded Odlyzko `zeros6.gz` file:
- 2,001,052 positive ordinates
- first ordinate: 14.134725142
- final ordinate T: 1,132,490.65871441
- compressed SHA-256: `6acacb4707c429bf368f32823a8eef0e0737b6318d3e144c78975a4986d155da`

For each integer n=2,...,100, the complex mean was computed over every supplied ordinate:
`z(n) = (1/N) * sum exp(i * gamma_j * log(n))`.

No stride or subsampling was used.

## 3. Classical mathematical reference

Landau's formula states, for fixed x>1,
`sum_{0<gamma<=T} x^rho = -(T/(2*pi))*Lambda(x) + O(log T)`,
where `rho=beta+i*gamma` ranges over non-trivial zeros and `Lambda(n)=log(p)` when `n=p^k), otherwise zero.

Reference:
- S. M. Gonek, “A Formula of Landau and Mean Values of ζ(s)”, which states Landau's formula and its uniform refinements: https://www.sas.rochester.edu/mth/people/faculty/gonek-steve/assets/pdf/8-landau-form.pdf
- MathWorld summary: https://mathworld.wolfram.com/LandausFormula.html
- A 2026 paper restating Landau's theorem: https://arxiv.org/abs/2601.18025

For the ordinate-only expression used here, set `rho=1/2+i*gamma`, which is the RH-conditioned form. Then `n^rho=sqrt(n)*exp(i*gamma*log(n))`. Dividing Landau's main term by the Riemann-von Mangoldt count
`N(T) ≈ (T/(2*pi))*(log(T/(2*pi))-1)+7/8`
gives the normalized prediction
`z(n) ≈ -Lambda(n)/(sqrt(n)*(log(T/(2*pi))-1))`.

Important: this transformation assumes the RH form `beta=1/2` and that the supplied ordinates represent the complete relevant zero list. The table itself is not a proof that no off-line zeros exist. Therefore the comparison is a consistency check, not an RH test.

## 4. Numerical result

Across all integers 2 through 100:
- Prime powers: 35 integers.
- Other integers: 64 integers.
- Mean resultant for prime powers: 0.04348137.
- Mean resultant for other integers: 0.0000030166.
- Median resultant for other integers: 0.0000025744.
- Maximum resultant for other integers: 0.0000089921.

For the 35 prime powers, the observed complex means match the normalized Landau main term:
- Mean relative complex error: 0.00006237.
- Maximum relative complex error: 0.00038715.

Across all 99 integers, complex RMSE against the normalized main-term prediction (zero for non-prime-powers): 0.00000314814.

The prime-power phase means point almost exactly in the negative real direction. Mean absolute angular deviation from pi: 0.00003695 radians; maximum: 0.00024523 radians.

The Riemann-von Mangoldt count approximation at the final ordinate is 2,001,051.37697, compared with 2,001,052 supplied ordinates.

### Selected values

| n | Type | Observed resultant | Complex error vs Landau main term |
|---:|---|---:|---:|
| 2 | prime power | 0.04414794 | 0.000001165 |
| 3 | prime power | 0.05713198 | 0.000000694 |
| 4 | prime power | 0.03121713 | 0.000000153 |
| 5 | prime power | 0.06483092 | 0.000000818 |
| 6 | other | 0.000001306 | 0.000001306 |
| 7 | prime power | 0.06624764 | 0.000000115 |
| 8 | prime power | 0.02207333 | 0.000001010 |
| 9 | prime power | 0.03298501 | 0.000000916 |
| 10 | other | 0.000001624 | 0.000001624 |
| 11 | prime power | 0.06512138 | 0.000001096 |
| 13 | prime power | 0.06407617 | 0.000001096 |
| 16 | prime power | 0.01560823 | 0.000000801 |
| 25 | prime power | 0.02899160 | 0.000001939 |
| 30 | other | 0.000002754 | 0.000002754 |
| 49 | prime power | 0.02503853 | 0.000000751 |
| 64 | prime power | 0.00780181 | 0.000003021 |
| 81 | prime power | 0.01099569 | 0.000001413 |
| 100 | other | 0.000008992 | 0.000008992 |

## 5. Interpretation

This is not an unexplained Ω phase law. It is a numerical recovery of the prime-power support and negative main-term phase predicted by the classical Landau explicit formula, in its RH-conditioned ordinate form.

The result is a useful independent consistency check of:
1. the supplied ordinate data;
2. the phase calculation;
3. the known arithmetic relationship between zeta zeros and prime powers.

The earlier block-permutation pilot RH-69 is not used as inferential evidence. It destroys within-block ordering and local correlations, so it is not an adequate null model for claims of prime-specific significance.

## 6. What this does and does not establish

ESTABLISHED NUMERICALLY FOR THE SUPPLIED TABLE:
- the prime-power/non-prime-power contrast across n=2,...,100;
- the negative phase direction for prime powers;
- close agreement with the normalized Landau main term.

NOT ESTABLISHED:
- the Riemann Hypothesis;
- completeness of the supplied critical-line list relative to all zeros if RH is false;
- a new Ω-specific invariant or mechanism;
- a novel result beyond known analytic number theory.

## 7. Next falsification gate

The next rigorous step is not to call this an Ω discovery. It is to:
1. derive the finite-T remainder and endpoint convention carefully;
2. compare with an independent implementation and a second zero dataset;
3. test additional n values with a preregistered range and report the dependence on T;
4. only then ask whether Ω geometry offers a genuinely new representation or prediction beyond Landau's formula.

Integrity:
NUMERICAL AGREEMENT ≠ PROOF OF RH.
KNOWN EXPLICIT FORMULA ≠ NEW Ω LAW.
CRITICAL-LINE DATA ≠ PROOF THAT ALL ZEROS LIE ON THE LINE.

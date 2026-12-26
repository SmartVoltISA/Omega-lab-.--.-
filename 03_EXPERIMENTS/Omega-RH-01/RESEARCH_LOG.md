# Ω-RH-01 — RESEARCH LOG

Public append-oriented working record for the Riemann Hypothesis investigation.

## 2026-08-26 — INIT

### Trigger

The Riemann Hypothesis was introduced as a possible mathematical problem to investigate through the Ω-Lab research process.

### Initial decision

Do not assume that the Ω-Lab Foundation solves RH. First reconstruct RH independently, then test whether a non-superficial mathematical correspondence exists.

### Initial target

`ζ(ρ)=0, 0<Re(ρ)<1  ⇒  Re(ρ)=1/2`

### Initial research architecture

```text
KNOWN MATHEMATICS
       ↓
EXACT RH FORMULATION
       ↓
KNOWN EQUIVALENCES / BARRIERS
       ↓
Ω-FOUNDATION COMPARISON
       ↓
MINIMAL MATHEMATICAL CONSTRUCTION
       ↓
COMPUTATIONAL / SYMBOLIC TESTS
       ↓
FALSIFICATION
       ↓
THEOREM CANDIDATE
       ↓
PROOF ATTEMPT
       ↓
INDEPENDENT AUDIT
```

### Important separation

The Ω-Foundation contains structural ideas such as distinction, relation, state, cycle, memory, prohibition, possibility and choice. Similar language alone is not mathematical evidence. A connection is accepted only when it can be expressed as a precise mathematical statement and checked.

### First external check

Independent public RH research repositories demonstrate that many apparently promising approaches have already encountered precise barriers. One useful model is the explicit preservation of failed approaches and no-go results. This supports using a permanent failure ledger in Ω-RH rather than repeatedly rediscovering dead ends.

### Status

`OPEN — BASELINE / NO CLAIM OF SOLUTION`

## 2026-08-26 — RH-31

### Siche / Krein–Rutman compactness attack

The continuum prime operator in the audited construction is a finite positive sum of truncated translations after the logarithmic change of variables. A finite sum of translations on an interval is not automatically compact merely because the interval is compact.

A stronger analytic obstruction was recorded: choose a sufficiently small interior support whose finitely many translated copies are disjoint, and use normalized oscillatory functions on that support. The sequence is bounded and weakly null, while the translated output retains a uniform positive L² norm. This contradicts the defining compactness property.

### Status

`KREIN–RUTMAN COMPACTNESS GATE: REJECTED FOR THE STATED SHIFT OPERATOR`

This is not an RH counterexample and does not disprove the spectral claim. It only removes the supplied compact-operator justification for simplicity.

### Next action

Find whether the correct spectral object is instead a compact resolvent, compact quadratic-form embedding, or another smoothing transform, and independently attack simplicity without assuming compactness of T.

## 2026-08-26 — RH-32

### Compact-resolvent replacement

The Siche construction explicitly decomposes the finite-cutoff Weil operator as

    QW_λ = A + Π − P.

The prime shift operator P is noncompact, so the Krein–Rutman compactness premise is rejected. The next candidate is different: the archimedean part A is an unbounded Fourier multiplier whose symbol is proportional to θ'(t), and θ'(t) grows logarithmically as |t|→∞. This suggests that A, rather than P, supplies the confining compact-resolvent mechanism.

For fixed λ, P contains only finitely many truncated shifts and is bounded; Π is finite rank in the displayed Fourier construction, subject to proving continuity of the polar evaluation functionals in the correct form topology. If A is self-adjoint with compact resolvent and Π−P is bounded self-adjoint on the same domain, then QW_λ is a bounded perturbation of A and inherits compact resolvent.

### Status

`COMPACT RESOLVENT OF QW_λ: PLAUSIBLE / KEY LEMMAS NOT YET PROVED`

This would restore a legitimate discrete-spectrum framework without claiming that P itself is compact.

### Required proofs

1. Exact Hilbert space and domain.
2. Exact archimedean multiplier and its lower bound/asymptotic.
3. Compactness of `(A+cI)^(-1)`.
4. Boundedness/form-boundedness of P_λ.
5. Continuity of Π_λ in the correct topology.
6. Self-adjointness and boundary consistency.
7. Only after these: simplicity of the ground state and λ→∞ convergence.

### Integrity

`NONCOMPACT P != NO SPECTRUM`

`COMPACT RESOLVENT CANDIDATE != PROOF`

`DISCRETE SPECTRUM != SIMPLE GROUND STATE`

`SIMPLE GROUND STATE != RH`

## 2026-08-26 — RH-33

### Compact-resolvent lemma established for the stated Fourier-cutoff model

The exact basis used in the audited Siche construction is the Fourier basis on the finite logarithmic interval, with

    L = 2 log λ,
    V_n(x) = exp(2π i n x/L),
    n ∈ Z.

The archimedean part is diagonal:

    A V_n = a_n V_n,
    a_n = θ'(nπ/log λ)/π.

Using the standard Riemann–Siegel asymptotic,

    θ'(t) = 1/2 log(|t|/(2π)) + O(t^-2),

we obtain a_n→+∞ as |n|→∞. Therefore the natural diagonal self-adjoint operator A has compact resolvent: the diagonal entries of `(A+cI)^(-1)` tend to zero.

The prime part is a finite sum of truncated translations for fixed λ. Each translation has norm ≤1, giving the finite bound

    ||P_λ|| ≤ 2 Σ_{p^k≤λ²} log(p)p^(-k/2) < ∞.

The polar vectors used by the construction have coefficients O(1/|n|), hence belong to ℓ²(Z). The polar term is consequently finite rank and bounded in this Fourier model.

Thus K_λ=Π_λ−P_λ is bounded self-adjoint, and

    QW_λ=A+K_λ

is self-adjoint on D(A), bounded below, and has compact resolvent by the bounded-perturbation theorem.

### Status

`COMPACT RESOLVENT OF QW_λ: ESTABLISHED FOR THE STATED FOURIER-CUTOFF MODEL`

This gives a legitimate discrete spectral framework at each fixed λ. It does not establish simplicity, λ→∞ convergence, or RH.

### Next attack

Attack S1 directly: determine whether the lowest eigenvalue is simple. The compact object available for Perron-type arguments is now the shifted resolvent of QW_λ, not P_λ itself. Candidate routes are positivity/irreducibility of a suitable resolvent, strict positivity of the ground state, or a direct variational nondegeneracy argument.

### Integrity

`P_λ noncompact ≠ QW_λ noncompact`

`COMPACT RESOLVENT ≠ SIMPLE GROUND STATE`

`FINITE-λ RESULT ≠ λ→∞ RESULT`

`NUMERICAL GAP ≠ PROOF`

`NO RH CLAIM`

## 2026-08-26 — RH-34

### Naive Fourier-cone positivity attack

The next obvious route was tested: use compactness of the shifted resolvent and apply Perron/Krein–Rutman in the standard positive orthant of Fourier coefficients.

A faithful finite reconstruction of the published QW matrix was used at λ² = 13, 23, 100 and 997 with N=10. For c safely above the lower spectral bound, the matrix of

    R_c = (cI − QW_λ)^(-1)

contains negative entries in every tested case; representative minima were approximately −6.64e−3, −3.94e−3, −6.44e−3 and −8.13e−3 respectively.

### Interpretation

The standard Fourier coefficient cone is therefore not an immediate positivity cone for the resolvent. This rejects the naive transfer

    compact resolvent -> entrywise positivity -> Perron simplicity.

It does NOT prove that no other cone or representation gives positivity improvement.

### Status

`FOURIER-CONE PERRON ROUTE: REJECTED AS NAIVE PROOF MECHANISM`

`S1: OPEN`

### Next attack

Move to the physical/logarithmic representation of the localized Weil form. Test whether the full quadratic form admits an irreducible Dirichlet-form or positivity-improving semigroup structure. Independently compare with the 2026 Suzuki screw-function formulation, which reports unconditional simplicity and evenness for sufficiently small intervals, and determine whether that mechanism can be extended to the λ-range relevant here.

### Integrity

`NEGATIVE MATRIX ENTRY ≠ NO POSITIVE CONE EXISTS`

`FINITE MATRIX ≠ CONTINUUM THEOREM`

`COMPACT RESOLVENT ≠ SIMPLE GROUND STATE`

`S1 OPEN`


## 2026-12-27 — RH-65: Odlyzko 2,001,052-zero extension

### Objective
Extend the small-sample numerical exploration to Andrew Odlyzko's published table of the first 2,001,052 non-trivial zero ordinates.

### Source check
The official Odlyzko table page identifies the first 2,001,052 zeros, with stated accuracy approximately 4e-9, in a 35 MB text file or 14 MB gzip file. SageMath package documentation independently confirms the dataset and accuracy.

Official source: https://www-users.cse.umn.edu/~odlyzko/zeta_tables/
Dataset: https://www-users.cse.umn.edu/~odlyzko/zeta_tables/zeros6.gz

### Execution integrity
The direct dataset endpoint was identified, but transfer into the current execution container failed. The full 2,001,052-value computation was NOT run in this session. No two-million-zero statistics, checksum or numerical conclusions are claimed.

### Artifact added
tools/analyze_odlyzko.py

The script checks the dataset count and ordering, unfolds adjacent gaps using the leading Riemann-von Mangoldt density, reports moments and quantiles, compares Poisson and GUE Wigner spacing models, measures 20-block stability and lag-1..20 autocorrelation, explores gamma_n log(p) phases, and records SHA-256.

Detailed protocol and status: RH-65_ODLYZKO_2001052_PROTOCOL_AND_STATUS.md

### Status
DATASET IDENTIFIED: PASS
TRANSFER IN THIS SESSION: FAIL / ENVIRONMENTAL
FULL COMPUTATION: NOT RUN
Ω-SPECIFIC LAW: NOT ESTABLISHED
RH PROOF: NOT CLAIMED

### Next action
Execute the committed script in an environment with access to the official dataset. Preserve the archive and checksum, then inspect the generated JSON before promoting any result to the evidence ledger.

### Integrity
PROTOCOL ≠ EXECUTION
DATASET DISCOVERY ≠ DATASET INGESTION
NUMERICAL FIT ≠ THEOREM
STATISTICAL SIGNATURE ≠ Ω-SPECIFIC LAW


## 2026-12-27 — RH-66: second dataset acquisition route

A PyPI distribution was verified as an alternative source: passagemath-database-odlyzko-zeta==10.8.16, universal wheel 13.5 MB, containing the same zeros6 dataset. Published wheel SHA-256:
`dbf3713b144c70fd51053a4e5b57b309cacf02aa51b95774017eeb72c3f11cfc`.

Both the original UMN gzip and the PyPI wheel binary downloads were attempted from the current execution environment and failed at the transfer layer. PyPI release metadata is accessible, but binary data is not available to this runtime.

Status:
PYPI MIRROR METADATA: VERIFIED
PUBLISHED WHEEL CHECKSUM: RECORDED
BINARY INGESTION: BLOCKED
FULL COMPUTATION: NOT RUN

No two-million-zero statistics are claimed. The next reproducible route is to download the wheel on a machine with package-index access, verify its SHA-256, inspect/extract the zeros6 member, and run the committed analyzer against the extracted data (adapting the parser if needed).


## 2026-12-27 — RH-67: full Odlyzko 2,001,052-zero computation

### Data received and validated

The user supplied the official `zeros6.gz` archive. It decompressed successfully.

- Compressed size: 14,369,780 bytes
- Decompressed size: 36,018,936 bytes
- SHA-256 of uploaded compressed file: `6acacb4707c429bf368f32823a8eef0e0737b6318d3e144c78975a4986d155da`
- Parsed ordinates: 2,001,052
- Adjacent gaps: 2,001,051
- All ordinates finite, positive, and strictly increasing.

### Full computation

The analyzer logic in `tools/analyze_odlyzko.py` was retrieved and run locally against the uploaded dataset with full-count enforcement.

Leading-density unfolding:
`s_n = gap * log(midpoint/(2*pi))/(2*pi)`.

Results:
- Mean spacing: 0.9999999696
- Population SD: 0.4075231273
- Minimum: 0.0054467830
- Maximum: 3.3034734266
- Median: 0.9673908413
- KS distance to GUE Wigner surmise: 0.0125227029
- KS distance to Poisson: 0.2919740203
- Lag-1 autocorrelation: -0.3488927828

Twenty contiguous blocks:
- Mean spacing range: 0.9999890040–1.0000091185
- SD range: 0.4009560709–0.4094393701
- GUE Wigner KS range: 0.0109435087–0.0192591854
- Poisson KS range: 0.2898175912–0.2981896762

The empirical spacing distribution is descriptively much closer to the GUE Wigner surmise than to Poisson, consistent with the established random-matrix picture. This is not a proof of RH and is not a new Ω law.

### Exploratory phase probes

Every 100th ordinate (20,011 points) was sampled for `gamma_n log(p) mod 2*pi`, p=2,3,5,7,11,13,17,19. Resultant lengths ranged from 0.04165 to 0.06995. The analyzer's naive Rayleigh approximations are not treated as inferential p-values: deterministic dependence, multiple testing, and lack of preregistered controls invalidate that interpretation. This remains exploratory only.

### Artifacts

Detailed results and limitations:
`03_EXPERIMENTS/Omega-RH-01/RH-67_ODLYZKO_FULL_2001052_RESULTS.md`

The existing analyzer remains:
`03_EXPERIMENTS/Omega-RH-01/tools/analyze_odlyzko.py`

### Status

DATASET INGESTION: PASS  
FULL COMPUTATION: PASS  
GUE/POISSON DESCRIPTIVE COMPARISON: COMPUTED  
BLOCK STABILITY: COMPUTED  
PRIME-PHASE PROBES: EXPLORATORY ONLY  
Ω-SPECIFIC NEW LAW: NOT ESTABLISHED  
RH PROOF: NOT CLAIMED

### Next operation

Test sensitivity to alternative unfolding methods; add dependence-aware null controls and an out-of-sample protocol before treating any phase structure as evidence for an Ω-specific mechanism.


## 2026-12-27 — RH-68: unfolding sensitivity and phase-probe audit

### Unfolding sensitivity

Recomputed the full 2,001,051 adjacent gaps using two alternative smooth Riemann-von Mangoldt unfoldings based on
`theta(T)=Im log Gamma(1/4+iT/2)-(T/2)log(pi)`:
1. local density `theta'(T_mid)/pi`;
2. integrated smooth counting increment `(theta(gamma_(n+1))-theta(gamma_n))/pi`.

Compared with the leading-density unfolding from RH-67:
- Mean spacings remained 0.99999996–0.99999997.
- Population SD remained 0.40752312–0.40752313.
- GUE Wigner KS distance remained 0.01252270284–0.01252270287.
- Poisson KS distance remained 0.29197402027–0.29197402047.
- The 20-block ranges remained effectively unchanged.

Conclusion: the global descriptive GUE-vs-Poisson result is robust to these tested smooth unfolding alternatives. This does not establish robustness to every possible unfolding procedure.

### Prime-phase audit

Recomputed `gamma_n log(p) mod 2*pi` using every ordinate, rather than every 100th only, and checked strides 1 through 1,000. Resultant lengths remained broadly similar across strides. The 20 contiguous blocks showed a decreasing resultant from the first to the last block for all tested primes, indicating a finite-range/block trend that must be modelled before inference.

No iid Rayleigh p-values are accepted as evidence. The phase result remains exploratory pending a preregistered trend-preserving null, multiple-testing correction, and held-out validation.

### Artifact

`03_EXPERIMENTS/Omega-RH-01/RH-68_UNFOLDING_SENSITIVITY_AND_PHASE_AUDIT.md`

### Status

UNFOLDING SENSITIVITY: PASS FOR GLOBAL DESCRIPTIVE CONCLUSION  
BLOCK ROBUSTNESS: PASS FOR THE TESTED ALTERNATIVE  
PHASE-PROBE INTERPRETATION: OPEN / NOT ESTABLISHED  
Ω-SPECIFIC LAW: NOT ESTABLISHED  
RH PROOF: NOT CLAIMED

### Next operation

Construct and preregister a smooth-trend-preserving null model for the prime-phase statistic before testing any prime-specific effect.


## 2026-12-27 — RH-69: prime-phase block-permutation pilot

A pilot surrogate test was run for the circular resultant of `gamma_n log(p) mod 2*pi` for p=2,3,5,7.

Construction: partition the adjacent-gap sequence into consecutive blocks of 1,000, permute gaps within each block, preserve each block's exact gap multiset and total, reconstruct ordinates, and compute phase resultants. NumPy RNG seed 20261227; 40 replicates.

Observed resultants (0.0441, 0.0571, 0.0648, 0.0662) exceeded all 40 surrogate values; surrogate maxima were below 0.00081. The plus-one empirical tail estimate is 1/41, only the resolution floor of this pilot.

Critical limitation: this surrogate destroys within-block ordering and local correlations and is not a validated null for zeta zeros. The result demonstrates sensitivity to gap ordering under this specific stress test, not a prime-specific law or valid statistical significance. No p-value is accepted.

Artifact:
`03_EXPERIMENTS/Omega-RH-01/RH-69_PRIME_PHASE_BLOCK_PERMUTATION_PILOT.md`

Status:
PILOT EXECUTED  
VALID PRIME-PHASE SIGNIFICANCE: NOT ESTABLISHED  
Ω-SPECIFIC LAW: NOT ESTABLISHED  
RH PROOF: NOT CLAIMED

Next: design and preregister a smooth-trend- and dependence-preserving null before any confirmatory phase test.


## 2026-12-27 — RH-70: prime-power phase signature identified as Landau's formula

### Question

The phase probe `exp(i * gamma_n * log(x))` showed nonzero resultants at `x=p`. To distinguish a prime-specific arithmetic signal from a generic phase artifact, the calculation was extended to every integer n=2,...,100, using every one of the 2,001,052 supplied ordinates.

### Numerical result

For each n:
`z(n) = mean_j exp(i * gamma_j * log(n))`.

Among 99 integer frequencies:
- 35 prime powers: mean resultant 0.04348137.
- 64 integers that are not prime powers: mean resultant 0.0000030166.
- Maximum resultant among non-prime-powers: 0.0000089921.
- Prime-power means point almost exactly at angle pi.
- Mean relative complex error against the normalized Landau main term: 0.00006237; maximum 0.00038715.
- Complex RMSE across all 99 integers: 0.00000314814.

The normalized prediction used was:
`z(n) ≈ -Lambda(n)/(sqrt(n)*(log(T/(2*pi))-1))`,
obtained from Landau's formula and the Riemann-von Mangoldt zero count, under the RH-conditioned substitution `rho=1/2+i*gamma`.

The Riemann-von Mangoldt count approximation at the last ordinate is 2,001,051.37697, versus 2,001,052 supplied ordinates.

### Mathematical identification

This is a numerical recovery of the prime-power support and negative main-term phase predicted by Landau's classical formula:
`sum_{0<gamma<=T} x^rho = -(T/(2*pi))*Lambda(x) + O(log T)`
for fixed x>1.

References:
- S. M. Gonek, “A Formula of Landau and Mean Values of ζ(s)”: https://www.sas.rochester.edu/mth/people/faculty/gonek-steve/assets/pdf/8-landau-form.pdf
- MathWorld, Landau's Formula: https://mathworld.wolfram.com/LandausFormula.html
- 2026 restatement of Landau's theorem: https://arxiv.org/abs/2601.18025

For ordinates alone, the normalized formula uses `rho=1/2+i*gamma`; therefore this is RH-conditioned. The supplied table is a list of critical-line ordinates and does not prove completeness of all zeros if RH is false. The numerical match is not a proof or an RH test.

### Artifacts

- `03_EXPERIMENTS/Omega-RH-01/RH-70_LANDAU_PRIME_POWER_PHASE_AUDIT.md`
- `03_EXPERIMENTS/Omega-RH-01/tools/landau_phase_audit.py`

The script requires NumPy and accepts the original gzip archive.

### Reinterpretation of RH-69

The block-permutation pilot remains a stress test only. It destroys within-block ordering and local correlations, so it is not a valid inferential null for prime-phase significance. No significance claim is carried forward from RH-69.

### Status

PRIME-POWER PHASE SIGNATURE: REPRODUCED  
LANDau FORMULA CONSISTENCY: STRONG NUMERICAL MATCH  
KNOWN MATHEMATICS IDENTIFIED: YES  
NEW Ω-SPECIFIC LAW: NOT ESTABLISHED  
RH PROOF: NOT CLAIMED

### Next operation

Check finite-T remainder terms and endpoint conventions, reproduce with an independent implementation/dataset, and determine whether Ω contributes any new representation or prediction beyond Landau's formula.


## 2026-12-27 — RH-71: finite-T Landau remainder audit

### Method

Using the same 2,001,052-ordinate `zeros6.gz` artifact, evaluated all ordinates up to eight actual cutoffs, and all integer frequencies n=2,...,100.

For each n and cutoff T:
`S_n(T)=sqrt(n) * sum_{gamma_j<=T} exp(i*gamma_j*log(n))`
and
`M_n(T)=-(T/(2*pi))*Lambda(n)`.

The ordinate-only computation assumes `rho=1/2+i*gamma`; it is therefore RH-conditioned and cannot detect off-line zeros.

### Finite-T result

Across 35 prime powers in n=2,...,100, mean relative remainder decreased from 6.3156% at T≈1,000 to 0.00619% at T=1,132,490.659. At the final cutoff the median was 0.00420% and maximum 0.03865% (n=64).

Across 64 non-prime-powers, the mean absolute sum magnitude at the final cutoff was 48.1061 and the maximum was 179.9356 (n=100). Across tested cutoffs the mean remained roughly 44–49, rather than scaling linearly with T. This is compatible with the fixed-n O(log T) remainder scale, but does not prove it.

The prime-power remainder is oscillatory, not monotone. The finite sample supports consistency with Landau's asymptotic pattern, not a new theorem.

### Independent implementation

A second C++17 implementation used long-double trigonometric evaluation and accumulation for selected n={2,3,4,5,6,7,10,30,64,100}. It consumed all 2,001,052 ordinates and reproduced the NumPy results to high relative precision (largest component discrepancy about 0.0032 at n=64, whose sum magnitude is about 124,895).

This is an independent numerical implementation on the same dataset, not independent data replication.

### Artifacts

- `03_EXPERIMENTS/Omega-RH-01/RH-71_FINITE_T_LANDAU_REMAINDER_AUDIT.md`
- `03_EXPERIMENTS/Omega-RH-01/tools/landau_finite_t_audit.py`
- `03_EXPERIMENTS/Omega-RH-01/tools/landau_independent_check.cpp`

### Status

FINITE-T TREND: COMPUTED  
PRIME-POWER MAIN TERM: NUMERICALLY CONSISTENT  
NON-PRIME-POWER GROWTH: NO LINEAR-IN-T GROWTH OBSERVED IN TESTED RANGE  
INDEPENDENT IMPLEMENTATION: PASS FOR SELECTED SUMS  
INDEPENDENT DATASET REPLICATION: NOT RUN  
RH PROOF: NOT CLAIMED  
NEW Ω-SPECIFIC LAW: NOT ESTABLISHED

### Next operation

Obtain an independent zero-ordinate dataset/segment and repeat the preregistered n-range and cutoff analysis. Resolve the precise finite-T endpoint convention before making any sharper remainder statement.


## 2026-12-27 — RH-72: independent LMFDB dataset source identified

LMFDB provides a genuinely independent zeta-zero dataset computed by David Platt. Its source page reports the first 103,800,788,359 zeros, imaginary-part precision ±2.5×10^-31, and completeness verified using a rigorous version of Turing's method.

Source: https://www.lmfdb.org/zeros/zeta/  
Method/source metadata: https://www.lmfdb.org/zeros/zeta/Source  
Bulk endpoint: https://beta.lmfdb.org/data/riemann-zeta-zeros/  
Reader: https://github.com/LMFDB/lmfdb/blob/master/lmfdb/zeros/zeta/platt_zeros.py

The reader documents an indexed compressed binary block format, not plain text. Source and method metadata were verified, but the raw bulk endpoint could not be accessed from the current runtime; no LMFDB binary data was ingested and no cross-dataset computation was run.

Artifact:
`03_EXPERIMENTS/Omega-RH-01/RH-72_LMFDB_INDEPENDENT_DATASET_INGESTION_GATE.md`

Status:
INDEPENDENT SOURCE IDENTIFIED: PASS  
SOURCE METADATA: VERIFIED  
RAW BINARY INGESTION: BLOCKED  
CROSS-DATASET REPLICATION: NOT RUN  
RH PROOF: NOT CLAIMED  
NEW Ω-SPECIFIC LAW: NOT ESTABLISHED

Next action: obtain the LMFDB index and binary blocks, use its reader, compare overlapping ordinates, then rerun the RH-71 protocol without changing the preregistered frequency range or cutoff design.


## 2026-12-27 — RH-73: independent LMFDB / Odlyzko overlap validation

### LMFDB shard ingested

The user supplied zeros_446000.dat. Its MD5 matched the exact entry in the previously supplied LMFDB md5.txt manifest.

- Size: 53,396,943 bytes
- MD5: 9a9ae274153bf74c5000600e3d3c2934 (manifest PASS)
- SHA-256: d6c322051c3ceaaecbb4ae3abde961df4c2baebbd2d6521b76d6daa4410a83ad
- Blocks: 1,000
- Decoded ordinates: 4,104,995
- Zero-index range: 721,914–4,826,908
- Height range: 446,000–2,546,000 (block boundaries)

The binary parser followed the public LMFDB platt_zeros.py format: 64-bit block count, 32-byte ddQQ block headers, and cumulative 104-bit integer values stored in 13-byte entries with scale 2^-101.

All blocks decoded exactly to EOF. Height and zero-index boundaries were contiguous; all ordinates were finite, strictly increasing, and indexed consecutively.

### Independent overlap with Odlyzko

Compared by absolute zero index, not nearest-neighbor matching:

- Common indices: 721,914–2,001,052
- Compared ordinates: 1,279,139
- Maximum absolute difference: 3.0267983675×10^-9
- Mean absolute difference: 4.9131192194×10^-10
- Median absolute difference: 3.4924596548×10^-10
- All 1,279,139 comparisons were within 4×10^-9.

Odlyzko's official table page states accuracy within 4×10^-9 for the first 2,001,052 zeros. The observed maximum discrepancy is inside that stated accuracy. LMFDB's source page states absolute precision ±2^-102 and completeness checked by a rigorous version of Turing's method.

### Interpretation

INDEPENDENT DATA OVERLAP: PASS.

This is an independent replication of 1,279,139 indexed ordinates within the published accuracy of the Odlyzko table. It does not prove RH: ordinate agreement between two critical-line datasets cannot rule out off-line zeros.

### Artifact

03_EXPERIMENTS/Omega-RH-01/RH-73_LMFDB_ODLYZKO_INDEPENDENT_OVERLAP.md

### Next operation

Acquire and validate the initial LMFDB shards below t=446,000, checking each block header before concatenation, then rerun the fixed RH-71 finite-T Landau audit on the independent LMFDB prefix.

### Status

LMFDB SHARD INGESTION: PASS
MANIFEST CHECKSUM: PASS
BINARY DECODING / CONTINUITY: PASS
INDEPENDENT OVERLAP: PASS (1,279,139 ordinates; max discrepancy < 4×10^-9)
FULL RH-71 LMFDB REPLICATION: NOT YET RUN
NEW Ω-SPECIFIC LAW: NOT ESTABLISHED
RH PROOF: NOT CLAIMED


## 2026-12-27 — RH-74: LMFDB initial-prefix acquisition gate and trailing-data audit

The complete initial prefix requires four shards, not only zeros_236000.dat:

- zeros_14.dat, [14, 5,000], MD5 56cfdb9e133098a294c145118fc33fa7
- zeros_5000.dat, [5,000, 26,000], MD5 63b2dbc694ea2945cd21e25a61ca83e9
- zeros_26000.dat, [26,000, 236,000], MD5 7fc16c2ba5ba195e26bdd6fb189d0a36
- zeros_236000.dat, [236,000, 446,000], MD5 ddfbc9694c23222e3407cb55c10f8477

Ranges are documented in the LMFDB data-format literature. The expected MD5 values were extracted from the user-supplied LMFDB md5.txt manifest.

An HTTPS download attempt for zeros_236000.dat failed at DNS resolution in the current runtime. No initial-prefix shard ingestion is claimed; all four files must be uploaded from a client with access to the LMFDB endpoint.

Additional integrity audit of the already uploaded zeros_2546000.dat: the file declares B=1001 blocks. Parsing those declared blocks consumes 57,571,366 of 57,630,106 bytes and yields 4,426,102 ordinates. The remaining 58,740 bytes begin with a repeated final-block header, but the payload differs and decodes beyond the declared t1 boundary. The trailing record is quarantined and excluded. This agrees with the official reader's warning about possible garbage at the end of at least one file.

Artifact: 03_EXPERIMENTS/Omega-RH-01/RH-74_LMFDB_INITIAL_PREFIX_ACQUISITION_GATE.md

Status: initial prefix acquisition BLOCKED by runtime DNS; zeros_2546000.dat declared blocks parsed; trailing bytes quarantined; full LMFDB RH-71 replication NOT RUN; RH proof NOT CLAIMED.


## 2026-12-27 — RH-75: full LMFDB prefix and independent RH-71 replication

The four newly supplied initial shards were ingested and their MD5 hashes matched the supplied manifest. Together with zeros_446000.dat they form a continuous validated prefix of 4,826,908 ordinates (zero-based indices 0–4,826,907), with contiguous block height and index boundaries and strict monotonicity.

Shard counts: zeros_14.dat 4,520; zeros_5000.dat 25,804; zeros_26000.dat 327,769; zeros_236000.dat 363,820; zeros_446000.dat 4,104,995.

The first 2,001,052 LMFDB ordinates were compared ordinal-by-ordinal with all 2,001,052 Odlyzko zeros6.gz ordinates. Maximum absolute difference was 3.0267983675e-9; mean 4.9066106023e-10; median 3.4924596548e-10. All 2,001,052 comparisons were within Odlyzko's stated 4e-9 accuracy.

The fixed RH-71 finite-T audit was rerun on LMFDB without changing n=2,...,100, the 35 prime-power / 64 non-prime-power split, the formula S_n(T)=sqrt(n) sum exp(i gamma log n), the Landau main term, or the eight actual cutoffs. LMFDB mean relative prime-power remainder at the eight cutoffs was respectively 0.063156091237, 0.008300054905, 0.000609297194, 0.000247169449, 0.000137697849, 0.000094938883, 0.000064149399, and 0.000061891760. These match the Odlyzko results to the precision expected from the tiny ordinate differences.

At the final cutoff T=1,132,490.658714411, LMFDB mean prime-power relative remainder was 0.006189176%; median 0.00419518%; maximum 0.03865397%. Mean absolute prime-power remainder was 26.4357. Mean non-prime-power sum magnitude was 48.1061.

Interpretation: independent data replication PASS. The full Odlyzko table and the fixed RH-71 numerical audit are reproduced on the independent LMFDB source. This is not a proof of RH: ordinate-only data cannot exclude off-critical-line zeros, and numerical consistency with Landau's formula is not a proof of its asymptotic bound.

Artifacts:

- 03_EXPERIMENTS/Omega-RH-01/RH-75_LMFDB_FULL_PREFIX_AND_RH71_REPLICATION.md
- 03_EXPERIMENTS/Omega-RH-01/RH-75_LMFDB_RH71_REPLICATION.json
- 03_EXPERIMENTS/Omega-RH-01/tools/rh75_lmfdb_replication.py

Status: five-shard LMFDB prefix PASS; manifest checks 5/5 PASS; full 2,001,052 ordinate overlap PASS within 4e-9; fixed RH-71 replication PASS; Ω-specific new law NOT ESTABLISHED; RH proof NOT CLAIMED.


## 2026-12-27 — RH-76: LMFDB extended-range replication and multiscale audit

### Extended LMFDB ingestion

Six LMFDB shards were checked against the supplied md5.txt manifest; all six MD5 checks passed. The declared blocks decode to 9,253,010 consecutive, finite, strictly increasing ordinates, ordinal 1 through 9,253,010, spanning the first ordinate 14.134725141734695 through 4,645,999.640834408. Total declared blocks: 2,212.

The final shard zeros_2546000.dat declares 1,001 blocks and contains 58,740 bytes after those declared blocks. The trailing bytes start with a header matching the last declared block but are not byte-identical to that block. They were quarantined and excluded. This handling follows the official reader's warning that at least one file may contain garbage after its declared blocks.

### Full independent overlap

All 2,001,052 Odlyzko zeros were compared ordinal-by-ordinal with LMFDB. Maximum absolute difference 3.0267983675e-9; mean 4.9066106023e-10; median 3.4924596548e-10. All 2,001,052 comparisons are within Odlyzko's stated 4e-9 accuracy.

### RH-71 finite-T Landau extension

The fixed n=2,...,100 protocol (35 prime powers, 64 non-prime-powers) was run on LMFDB through T≈4,645,999.641 using the same original eight cutoffs plus eight extension cutoffs. At the final ordinate, mean prime-power relative remainder is 0.0017080146%; median 0.0011155220%; maximum 0.0109593697%; mean absolute prime-power remainder 26.27238; mean non-prime-power sum magnitude 52.17898. The mean relative remainder is not strictly monotone: it rises slightly from 0.00167692% at T≈4m to 0.00170801% at the final endpoint.

The first eight cutoffs reproduce RH-75. The ordinate-only Landau sum assumes rho=1/2+i*gamma and is RH-conditioned; it cannot detect off-line zeros and does not prove an asymptotic remainder bound.

### Multiscale unfolded-gap audit

Across 9,253,009 unfolded gaps, leading-density mean spacing is 0.9999999952, population SD 0.4098830279, GUE Wigner KS distance 0.0102206022, Poisson KS distance 0.2898199003, and lag-1 autocorrelation -0.3458066404. Local theta-derivative and integrated-theta unfoldings give practically identical global results.

Across three consecutive data segments, GUE KS distances decrease 0.01252270 → 0.01018021 → 0.00927857; SD increases 0.40752313 → 0.40992940 → 0.41091591. Across 20 equal-count blocks, mean spacing remains within 0.9999984391–1.0000020499; SD spans 0.40468365–0.41125127; lag-1 ACF spans -0.35237934 to -0.34391908. Lag autocorrelation falls from -0.34581 at lag 1 to -0.00063 at lag 9, with small residual oscillations.

Interpretation: there is no obvious sharp, persistent boundary at the tested 20-block resolution. There is a gradual finite-height trend in SD and GUE distance. This is exploratory and is not yet a unique quantitative prediction derived from Ω.

### Ω operational test candidate

A candidate horizon test was recorded: unfold with u_n=theta(gamma_n)/pi; monitor window features (mean gap, SD, lag-1 ACF, GUE distance); define a candidate horizon as a persistent change point in at least two non-mean features that survives a dependence-preserving moving-block null and repeats on held-out data. The present data do not show a sharp break at the tested resolution. The candidate is not a theorem or a completed confirmatory test; explicit Ω operators must first derive a directional quantitative prediction.

### Artifacts

- 03_EXPERIMENTS/Omega-RH-01/RH-76_LMFDB_MULTISCALE_AUDIT.md
- 03_EXPERIMENTS/Omega-RH-01/RH-76_LMFDB_MULTISCALE_AUDIT.json
- 03_EXPERIMENTS/Omega-RH-01/tools/rh76_multiscale_lmfdb_audit.py

Status: six-shard ingestion PASS; manifest 6/6 PASS; continuous 9,253,010-ordinate prefix PASS; final-shard trailing bytes quarantined; full Odlyzko overlap PASS; RH-71 extended to T≈4.646m; multiscale diagnostics computed; sharp Ω horizon transition NOT OBSERVED at tested resolution; new Ω law NOT ESTABLISHED; RH proof NOT CLAIMED.


### RH-76 supplementary audit — whole-block permutation pilot

After the main RH-76 calculations, a coarse block-order permutation pilot tested the observed linear trends in four block features: mean spacing, SD, GUE KS distance, and lag-1 ACF. Whole contiguous blocks were permuted, preserving their internal gap order and local dependence; cross-block dependence is not preserved. 100,000 permutations were run at each of 10, 20, and 40 equal-count block resolutions.

Max-statistic p-values corrected across the four features within each resolution:

- 10 blocks: p=0.00123999; standardized trend magnitudes (mean, SD, GUE KS, ACF1) = 0.224, 2.610, 2.526, 2.649.
- 20 blocks: p<1e-5; standardized trend magnitudes = 0.132, 3.657, 3.447, 3.721.
- 40 blocks: p<1e-5; standardized trend magnitudes = 0.096, 5.132, 4.785, 5.217.

The mean-spacing trend is negligible; SD, GUE distance, and lag-1 ACF show ordered trends across all three resolutions. This supports a gradual scale-dependent change under this coarse block-order null, but does not identify its cause. The p-values are not corrected across the three exploratory resolutions, and the test is not a final moving-block null or an Ω-specific confirmation.

Conclusion remains: no sharp horizon boundary is observed at the tested resolutions; a gradual scale trend is detectable. Confirmatory work still requires an explicit Ω-derived directional prediction and a dependence-preserving moving-block null.

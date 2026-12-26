# Ω-RH-65 — Odlyzko 2,001,052-zero analysis: protocol and status

Date: 2026-12-27  
Track: Ω-RH-01  
Status: DATA SOURCE VERIFIED / FULL COMPUTATION BLOCKED BY DATA TRANSFER  
No proof is claimed.

## Objective

Extend the small-sample exploration to Andrew Odlyzko's published table of the first 2,001,052 non-trivial zero ordinates.

Official source: https://www-users.cse.umn.edu/~odlyzko/zeta_tables/

The source page identifies 2,001,052 zeros, stated accuracy about 4e-9, a 35 MB text file and a 14 MB gzip file. SageMath documentation independently confirms the same dataset and accuracy:
https://doc.sagemath.org/html/en/reference/spkg/database_odlyzko_zeta.html

Dataset endpoint:
https://www-users.cse.umn.edu/~odlyzko/zeta_tables/zeros6.gz

## Execution integrity

The official source page and dataset metadata were inspected. The direct gzip endpoint was identified, but transfer into the current execution container failed. Therefore the full 2,001,052-value computation was NOT run in this session. No two-million-zero statistics, checksum or numerical conclusions are claimed.

## Reproducible analysis implementation

Added tools/analyze_odlyzko.py. It:
1. downloads or accepts a local zeros6.gz file;
2. parses numeric ordinates and ignores textual headers;
3. checks exact count, positivity, finiteness and strict monotonicity;
4. computes adjacent gaps and unfolds them with the leading Riemann-von Mangoldt density;
5. reports spacing mean, population standard deviation, quantiles, minimum and maximum;
6. compares empirical spacings with Poisson and the GUE Wigner surmise using KS distances;
7. reports 20 contiguous-block diagnostics and lag-1 through lag-20 autocorrelations;
8. computes exploratory phase diagnostics gamma_n log(p) modulo 2 pi for small primes;
9. records SHA-256 and source-file size.

Run with:
python3 tools/analyze_odlyzko.py --download --output odlyzko_zeros6_analysis.json

Or:
python3 tools/analyze_odlyzko.py --input /path/to/zeros6.gz --output odlyzko_zeros6_analysis.json

Requires Python 3.10+ and uses only the standard library.

## Controls and interpretation

- Poisson is a null model for uncorrelated spacings.
- The GUE Wigner surmise is an approximation, not the exact finite-N GUE spacing law.
- Leading-density unfolding does not remove every finite-height correction; block diagnostics are retained.
- A smaller KS distance is descriptive, not a proof.
- Prime-phase probes are exploratory and involve multiple comparisons. They cannot be promoted to Ω invariants without preregistration, suitable null models and independent replication.
- Published ordinates have finite precision; their decimal representations are not exact mathematical zeros.

## Ω questions

Ω-RH-B: Are blockwise spacing statistics and short-lag correlations stable after unfolding?

Ω-RH-C: Do phases gamma_n log(p) modulo 2 pi show reproducible structure beyond suitable uniform-phase and shuffled-sequence null models?

Ω-RH-D: Can the geometry of relations produce a pre-registered statistic and out-of-sample prediction that adds explanatory power beyond standard models?

No Ω-specific law is currently established.

## Current result

DATASET IDENTIFIED: PASS  
TRANSFER IN THIS SESSION: FAIL / ENVIRONMENTAL  
2,001,052-ZERO COMPUTATION: NOT RUN  
Ω-SPECIFIC NEW LAW: NOT ESTABLISHED  
RH PROOF: NOT CLAIMED

## Next operation

Execute the script in an environment with access to the official source. Preserve the original compressed file and SHA-256. Inspect the generated JSON before promoting any result to the evidence ledger.

Integrity rules:
PROTOCOL IS NOT EXECUTION.
DATASET DISCOVERY IS NOT DATASET INGESTION.
NUMERICAL FIT IS NOT A THEOREM.
STATISTICAL SIGNATURE IS NOT AN Ω-SPECIFIC LAW.


## 8. Follow-up acquisition attempt — 2026-12-27

A second acquisition route was checked through PyPI:
https://pypi.org/project/passagemath-database-odlyzko-zeta/10.8.16/

The release page confirms that its 13.5 MB universal wheel contains the same zeros6 dataset and publishes the wheel SHA-256:
`dbf3713b144c70fd51053a4e5b57b309cacf02aa51b95774017eeb72c3f11cfc`

The original UMN gzip endpoint and the PyPI wheel endpoint were both attempted from the current execution container; both transfers failed at the environment/network layer. The web-accessible release metadata was readable, but the binary payload was not available to the computation runtime.

Alternative acquisition on a machine with package-index access:

1. `python -m pip download --no-deps passagemath-database-odlyzko-zeta==10.8.16`
2. Inspect the wheel archive and extract its zeros6 data file.
3. Verify the wheel SHA-256 against the value above.
4. Pass the extracted data file to the analyzer after adapting its input parser if the wheel's stored format differs from the upstream text format.

This is a verified alternative distribution channel, not a completed dataset ingestion.

## 9. Current status after retry

UMN binary transfer: BLOCKED  
PyPI wheel transfer: BLOCKED  
PyPI metadata and published checksum: VERIFIED  
Full numerical analysis: NOT RUN  
No numerical result is inferred from package metadata.

# Ω-RH-72 — Independent LMFDB zero dataset: source verification and ingestion gate

Date: 2026-12-27  
Track: Ω-RH-01  
Status: INDEPENDENT SOURCE VERIFIED / BINARY INGESTION NOT COMPLETED

## 1. Why a second source is required

RH-71 used two independent numerical implementations on the same Odlyzko input. That checks implementation consistency, but it is not independent data replication. A second dataset produced by a separate computation is required.

## 2. Independent source identified

LMFDB's zeta-zero database states:
- first 103,800,788,359 zeros above the real line;
- stored imaginary parts precision ±2.5×10^-31;
- zeros computed by David Platt;
- completeness verified using a rigorous version of Turing's method.

Source page:
https://www.lmfdb.org/zeros/zeta/

Source-method page:
https://www.lmfdb.org/zeros/zeta/Source

Raw bulk data endpoint linked by LMFDB:
https://beta.lmfdb.org/data/riemann-zeta-zeros/

Reader implementation:
https://github.com/LMFDB/lmfdb/blob/master/lmfdb/zeros/zeta/platt_zeros.py

The LMFDB reader documents a compressed binary block format and an index database. It reconstructs ordinates using a block offset plus an integer multiple of 2^-101. This is not a plain text file and requires the index plus binary block files or a compatible reader.

## 3. Acquisition result

The LMFDB source and methodology pages were readable and verified. The raw bulk endpoint was not accessible through the current web/runtime network route; no binary payload or index database was ingested. No LMFDB-derived numerical computation has been performed.

Therefore:
INDEPENDENT SOURCE IDENTIFIED: PASS  
SOURCE METHOD / COMPLETENESS METADATA: VERIFIED FROM LMFDB  
RAW BINARY TRANSFER: BLOCKED IN CURRENT RUNTIME  
LMFDB DATA INGESTION: NOT RUN  
CROSS-DATASET NUMERICAL REPLICATION: NOT RUN

## 4. Planned replication protocol

After obtaining the LMFDB index and relevant raw data blocks:

1. Use LMFDB's own reader or an independently audited parser.
2. Extract a contiguous ordinate segment overlapping the Odlyzko range, preferably first 100,000 or first 2,001,052 zeros.
3. Compare ordinates against Odlyzko values, accounting for their different stated precision.
4. Run the preregistered Landau sums for n=2,...,100 at matched actual T cutoffs.
5. Compare prime-power main-term errors, non-prime-power sums, and finite-T scaling.
6. Keep LMFDB source provenance, file hashes, parser version, and exact zero-index ranges.
7. If the LMFDB source returns only a subset or a different representation, record that limitation rather than filling gaps.

## 5. Integrity

A second implementation on the same Odlyzko file is not an independent dataset.
A database source being identified is not the same as its binary data being acquired.
LMFDB's statement that its listed zeros have real part 1/2 describes the database's stored zero set; it does not constitute a proof of RH.
No RH proof or new Ω-specific law is claimed.

# RH-73 — LMFDB / Odlyzko independent ordinate overlap

Date: 2026-12-27

## Objective

Ingest the LMFDB shard zeros_446000.dat, validate it against the published LMFDB file manifest and binary reader specification, then compare every ordinate in its overlap with the previously ingested Odlyzko zeros6.gz table.

This is an independent-source data replication check. It is not a proof of the Riemann Hypothesis.

## Sources and format

- LMFDB source/method page: https://www.lmfdb.org/zeros/zeta/Source
- LMFDB raw-data directory: https://beta.lmfdb.org/data/riemann-zeta-zeros/
- Official reader: https://github.com/LMFDB/lmfdb/blob/main/lmfdb/zeros/zeta/platt_zeros.py
- Odlyzko table page: https://www-users.cse.umn.edu/~odlyzko/zeta_tables/

The LMFDB reader specifies a file-level unsigned 64-bit block count, followed by blocks with a 32-byte ddQQ header and 13-byte integer increments. Each ordinate is reconstructed as gamma = t0 + Z * 2^-101, where Z is the cumulative 104-bit integer within that block. The implementation used this documented layout and reset the cumulative integer at each block.

LMFDB states that its ordinates are stored with absolute precision ±2^-102 and that completeness was checked using a rigorous version of Turing's method. Odlyzko states that the first 2,001,052 ordinates are accurate to within 4×10^-9.

## Input artifact validation

File: zeros_446000.dat

- Size: 53,396,943 bytes
- File MD5: 9a9ae274153bf74c5000600e3d3c2934
- Manifest entry: 9a9ae274153bf74c5000600e3d3c2934 *zeros_446000.dat
- MD5 vs uploaded md5.txt: PASS
- SHA-256: d6c322051c3ceaaecbb4ae3abde961df4c2baebbd2d6521b76d6daa4410a83ad

Decoded structure:

- Block count: 1,000
- Decoded ordinates: 4,104,995
- Sum of per-block Nt1-Nt0: 4,104,995
- First zero index: 721,914
- Last zero index: 4,826,908
- First block starts at t0 = 446,000
- Last block ends at t1 = 2,546,000
- First decoded ordinate: approximately 446,000.1306443616
- Last decoded ordinate: approximately 2,545,999.727392071

Integrity checks:

- Every block header and payload fits exactly; parser ends at byte 53,396,943.
- All 1,000 block height boundaries are contiguous.
- All 1,000 block zero-index boundaries are contiguous.
- Decoded zero indices are consecutive.
- All ordinates are finite and strictly increasing.
- No truncated blocks or trailing bytes detected.

## Independent overlap comparison

Odlyzko input:

- File: zeros6.gz
- Ordinates: 2,001,052
- Height range: approximately 14.1347 to 1,132,490.658714411

The overlap is by the absolute zero index, not by nearest-neighbor matching:

- First common index: 721,914
- Last common index: 2,001,052
- Number of compared ordinates: 1,279,139

For each common index n, compare the decoded LMFDB ordinate with the n-th Odlyzko ordinate.

Results (absolute differences, using the displayed Odlyzko decimal values):

- Maximum absolute difference: 3.0267983675×10^-9
- Mean absolute difference: 4.9131192194×10^-10
- Median absolute difference: 3.4924596548×10^-10
- Comparisons within 1×10^-9: 1,103,439 / 1,279,139
- Comparisons within 2×10^-9: 1,230,758 / 1,279,139
- Comparisons within 4×10^-9: 1,279,139 / 1,279,139

The maximum observed discrepancy is below Odlyzko's stated 4×10^-9 accuracy. The comparison therefore supports agreement of all 1,279,139 shared indexed ordinates within the published accuracy of the Odlyzko table. It does not mean the rounded Odlyzko decimals are bitwise identical to LMFDB's higher-precision values.

## Interpretation

INDEPENDENT DATA OVERLAP: PASS.

Two separately produced datasets agree on 1,279,139 zero ordinates, aligned by absolute zero index, to within the stated Odlyzko accuracy. The LMFDB shard's checksum, block structure, index continuity, height continuity, and monotonicity also pass.

This is a meaningful independent replication of the ordinate data over the overlap. It is not a proof of RH: both datasets provide ordinates on the critical line, and this comparison alone does not establish that no off-critical-line zeros exist.

## Next operation

Use the LMFDB shards covering the initial range below t=446,000 to reconstruct the full prefix, then rerun the fixed RH-71 finite-T Landau audit on LMFDB data. The manifest contains earlier shard names including zeros_14.dat, zeros_5000.dat, zeros_26000.dat, and zeros_236000.dat; their exact boundaries must be checked from their headers before concatenation.

## Reproducibility

The uploaded raw LMFDB shard and Odlyzko gzip archive were parsed in the execution environment. Checksums and numerical validation values are recorded above. The parser follows the public LMFDB reader's binary layout. No claim is made that the raw data files themselves have been committed to this repository.

## Status

- LMFDB shard acquisition: PASS
- Manifest MD5: PASS
- Binary decoding: PASS
- Block/index continuity: PASS
- Strict ordinate ordering: PASS
- Independent overlap: PASS (1,279,139 ordinates within 4×10^-9)
- Full independent RH-71 rerun: NOT YET RUN
- New Ω-specific law: NOT established
- RH proof: NOT claimed

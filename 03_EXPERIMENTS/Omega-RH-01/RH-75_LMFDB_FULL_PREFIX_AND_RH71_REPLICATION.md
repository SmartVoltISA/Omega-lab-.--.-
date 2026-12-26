# RH-75 — Full LMFDB prefix and independent RH-71 replication

Date: 2026-12-27

## Objective

Validate the four newly supplied initial LMFDB shards, join them to the previously validated zeros_446000.dat shard, compare the full first 2,001,052 ordinates against Odlyzko, and rerun the fixed RH-71 finite-T Landau audit without changing its n-range or cutoff design.

## 1. Input validation

All five required shards were parsed using the documented LMFDB binary layout: a little-endian uint64 block count; per-block little-endian ddQQ header; then Nt1-Nt0 unsigned 13-byte little-endian increments, cumulatively decoded as gamma=t0+Z*2^-101.

| File | Bytes | Blocks | Ordinates | Zero indices (0-based) | Height boundaries | MD5 |
|---|---:|---:|---:|---|---|---|
| zeros_14.dat | 58,800 | 1 | 4,520 | 0–4,519 | 14,000–5,000 | 56cfdb9e133098a294c145118fc33fa7 |
| zeros_5000.dat | 335,780 | 10 | 25,804 | 4,520–30,323 | 5,000–26,000 | 63b2dbc694ea2945cd21e25a61ca83e9 |
| zeros_26000.dat | 4,264,205 | 100 | 327,769 | 30,324–358,092 | 26,000–236,000 | 7fc16c2ba5ba195e26bdd6fb189d0a36 |
| zeros_236000.dat | 4,732,868 | 100 | 363,820 | 358,093–721,912 | 236,000–446,000 | ddfbc9694c23222e3407cb55c10f8477 |
| zeros_446000.dat | 53,396,943 | 1,000 | 4,104,995 | 721,913–4,826,907 | 446,000–2,546,000 | 9a9ae274153bf74c5000600e3d3c2934 |

All five MD5 values match the supplied LMFDB manifest. Each file parsed exactly to EOF; no truncated blocks or trailing bytes were present in these five shards. All block height and index boundaries, including boundaries between adjacent files, are contiguous. All decoded ordinates are finite and strictly increasing.

Combined validated prefix: 4,826,908 ordinates, zero indices 0–4,826,907, height boundaries 14–2,546,000. First ordinate: 14.134725141734695. Last ordinate: 2,545,999.727392071.

Index convention: LMFDB Nt0/Nt1 values are zero-based half-open index intervals. Ordinal numbers in prose are one-based. Thus zero index 721,913 is ordinal 721,914.

## 2. Full independent overlap with Odlyzko

Compared the first 2,001,052 LMFDB ordinates with all 2,001,052 Odlyzko zeros6.gz ordinates, aligned by ordinal position (not nearest-neighbor matching).

- Compared ordinates: 2,001,052 / 2,001,052
- Maximum absolute difference: 3.0267983675×10^-9
- Mean absolute difference: 4.9066106023×10^-10
- Median absolute difference: 3.4924596548×10^-10
- Within 1×10^-9: 1,727,899
- Within 2×10^-9: 1,924,249
- Within 4×10^-9: 2,001,052 (100%)

All differences are within Odlyzko's stated 4×10^-9 accuracy. This completes the independent ordinate overlap across the entire Odlyzko table, not merely the later partial overlap from RH-73.

## 3. Fixed RH-71 finite-T Landau audit on LMFDB

Protocol held fixed:

- Frequencies: every integer n=2,...,100 (99 frequencies).
- Prime powers in this range: 35; non-prime-powers: 64.
- Sum: S_n(T)=sqrt(n) * sum_{gamma_j<=T} exp(i*gamma_j*log(n)).
- Main term: M_n(T)=-(T/(2*pi))*Lambda(n).
- Relative remainder for prime powers: |S_n(T)-M_n(T)|/|M_n(T)|.
- Cutoffs: the same eight actual Odlyzko ordinates selected below nominal heights 1,000; 10,000; 100,000; 250,000; 500,000; 750,000; 1,000,000; and the final ordinate.

LMFDB and Odlyzko are aligned by zero ordinal. Therefore each cutoff uses the same zero index and the same actual T in both datasets.

| T | Mean relative remainder, LMFDB | Mean relative remainder, Odlyzko | Mean |S_n| for non-prime-powers, LMFDB |
|---:|---:|---:|---:|
| 999.791571557 | 0.063156091237 | 0.063156091183 | 47.95650972 |
| 9,998.85039709 | 0.008300054905 | 0.008300054853 | 45.46291376 |
| 99,999.700948591 | 0.000609297194 | 0.000609297139 | 47.87548744 |
| 249,999.776496077 | 0.000247169449 | 0.000247169383 | 49.48948769 |
| 499,999.671073662 | 0.000137697849 | 0.000137697797 | 48.55510626 |
| 749,999.994987797 | 0.000094938883 | 0.000094938816 | 44.29264111 |
| 999,999.793417127 | 0.000064149399 | 0.000064149355 | 48.52336115 |
| 1,132,490.658714411 | 0.000061891760 | 0.000061891716 | 48.10609629 |

At the final cutoff, LMFDB mean prime-power relative remainder is 0.006189176%, median is 0.00419518%, and maximum is 0.03865397%. Mean absolute prime-power remainder is 26.4357. Mean absolute sum over the 64 non-prime-powers is 48.1061; maximum is 179.9355.

Across all 99 frequencies, the maximum absolute difference between the complex sums computed from LMFDB and Odlyzko at the same cutoff was at most 1.5743×10^-4 over the eight cutoffs. At the final cutoff it was 1.4692×10^-4. These small residual differences are consistent with the ordinate discrepancies bounded above.

## 4. Interpretation and limits

INDEPENDENT DATA REPLICATION: PASS.

The entire 2,001,052-ordinate Odlyzko table is independently reproduced by LMFDB within Odlyzko's stated precision. The fixed RH-71 finite-T numerical audit also reproduces the same cutoff trends and statistics to the precision expected from the two datasets' tiny ordinate differences.

This supports the integrity and reproducibility of the numerical computation. It does not prove the Riemann Hypothesis. Both inputs used here are lists of critical-line ordinates; their agreement does not exclude additional zeros off the critical line. The Landau comparison remains an ordinate-only, RH-conditioned numerical consistency check, not a proof of its asymptotic remainder bound.

## 5. Reproducibility artifacts

- Script: tools/rh75_lmfdb_replication.py
- Machine-readable results: RH-75_LMFDB_RH71_REPLICATION.json
- This report: RH-75_LMFDB_FULL_PREFIX_AND_RH71_REPLICATION.md

Command:

```bash
python rh75_lmfdb_replication.py --data-dir /path/to/lmfdb-shards --odlyzko /path/to/zeros6.gz
```

The script verifies the five expected MD5 values, parses and validates the blocks, verifies shard continuity, checks all 2,001,052 overlapping ordinates, and reruns the fixed eight-cutoff n=2..100 audit.

## Status

- Four initial LMFDB shard ingestions: PASS
- Five-shard continuous prefix: PASS
- Manifest MD5 checks: 5/5 PASS
- Full Odlyzko overlap: 2,001,052/2,001,052 within 4×10^-9
- RH-71 finite-T audit on LMFDB: PASS
- Independent numerical replication: PASS
- New Ω-specific law: NOT ESTABLISHED
- Riemann Hypothesis proof: NOT CLAIMED

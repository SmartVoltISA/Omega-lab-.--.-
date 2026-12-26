# RH-74 — LMFDB initial-prefix acquisition gate

Date: 2026-12-27

## Objective

Acquire the four initial LMFDB data shards needed to reconstruct the complete initial zero-ordinate prefix, then repeat the fixed RH-71 finite-T Landau audit on independent LMFDB data.

## Required shards

The documented initial file partition is:

| File | Height interval | Expected MD5 from supplied LMFDB manifest |
|---|---:|---|
| zeros_14.dat | [14, 5,000] | 56cfdb9e133098a294c145118fc33fa7 |
| zeros_5000.dat | [5,000, 26,000] | 63b2dbc694ea2945cd21e25a61ca83e9 |
| zeros_26000.dat | [26,000, 236,000] | 7fc16c2ba5ba195e26bdd6fb189d0a36 |
| zeros_236000.dat | [236,000, 446,000] | ddfbc9694c23222e3407cb55c10f8477 |

Direct downloads:

- https://beta.lmfdb.org/data/riemann-zeta-zeros/zeros_14.dat
- https://beta.lmfdb.org/data/riemann-zeta-zeros/zeros_5000.dat
- https://beta.lmfdb.org/data/riemann-zeta-zeros/zeros_26000.dat
- https://beta.lmfdb.org/data/riemann-zeta-zeros/zeros_236000.dat

These four shards are all required. Downloading only zeros_236000.dat would leave the earlier prefix missing, so it would not permit a full initial-prefix reconstruction.

## Acquisition attempt

The execution environment attempted to download zeros_236000.dat from the official LMFDB endpoint using HTTPS and the documented human=1 cookie. The request failed at DNS resolution (Could not resolve host: beta.lmfdb.org). No partial download was accepted and no ingestion is claimed for any of the four missing initial shards.

## Additional audit: zeros_2546000.dat trailing bytes

The already uploaded zeros_2546000.dat has a declared block count B=1001. Parsing exactly those declared blocks consumes 57,571,366 bytes and decodes 4,426,102 ordinates over the declared index range 4,826,908–9,253,010. The file is 57,630,106 bytes, leaving 58,740 trailing bytes.

Those trailing bytes begin with a 32-byte header repeating the final declared block's t0, t1, Nt0 and Nt1 fields, but the 13-byte payload does not byte-match the preceding block and its cumulative decode ends above the block's t1 boundary. Therefore the trailing record is quarantined and excluded; it must not be appended as valid zero data. This is consistent with the official reader's warning that at least one file may contain extra garbage after its declared blocks.

## Next action

Obtain the four listed initial shards from a client with access to beta.lmfdb.org and upload them to the research session. Verify each MD5 against the supplied manifest, parse only the declared blocks using the official LMFDB format, verify contiguous height/index boundaries across all shards and the already validated zeros_446000.dat shard, and only then run the fixed RH-71 protocol.

## Status

- Initial four-shard acquisition: BLOCKED by runtime DNS; user upload required
- Required MD5 values: extracted from supplied manifest
- Initial prefix ingestion: NOT RUN
- zeros_2546000.dat declared blocks: parsed; trailing 58,740 bytes quarantined
- Full independent LMFDB RH-71 rerun: NOT RUN
- RH proof: NOT CLAIMED

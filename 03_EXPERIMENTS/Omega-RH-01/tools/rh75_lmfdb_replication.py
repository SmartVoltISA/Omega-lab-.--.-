#!/usr/bin/env python3
"""Independent LMFDB/Odlyzko overlap and RH-71 finite-T replication.

Usage:
  python rh75_lmfdb_replication.py --data-dir /path/to/shards --odlyzko /path/to/zeros6.gz

Requires NumPy. Binary layout follows the public LMFDB platt_zeros.py reader:
uint64 block count; per block <ddQQ header; count=(Nt1-Nt0) 13-byte
little-endian increments; ordinate=t0+cumulative_integer*2^-101.
"""
from __future__ import annotations
import argparse, gzip, hashlib, json, math, os, struct
import numpy as np

EXPECTED_MD5 = {
    "zeros_14.dat": "56cfdb9e133098a294c145118fc33fa7",
    "zeros_5000.dat": "63b2dbc694ea2945cd21e25a61ca83e9",
    "zeros_26000.dat": "7fc16c2ba5ba195e26bdd6fb189d0a36",
    "zeros_236000.dat": "ddfbc9694c23222e3407cb55c10f8477",
    "zeros_446000.dat": "9a9ae274153bf74c5000600e3d3c2934",
}
ORDER = list(EXPECTED_MD5)
TARGET_HEIGHTS = [1000, 10000, 100000, 250000, 500000, 750000, 1000000, None]

def hashes(path):
    md5, sha = hashlib.md5(), hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            md5.update(chunk); sha.update(chunk)
    return md5.hexdigest(), sha.hexdigest()

def parse_lmfdb(path):
    raw = open(path, "rb").read()
    if len(raw) < 8:
        raise ValueError(f"{path}: shorter than file header")
    nblocks = struct.unpack_from("<Q", raw, 0)[0]
    pos, ordinates, blocks = 8, [], []
    for block_id in range(nblocks):
        if pos + 32 > len(raw):
            raise ValueError(f"{path}: truncated header at block {block_id}")
        t0, t1, nt0, nt1 = struct.unpack_from("<ddQQ", raw, pos)
        pos += 32
        count = nt1 - nt0
        if count < 0 or pos + count * 13 > len(raw):
            raise ValueError(f"{path}: invalid/truncated payload at block {block_id}")
        z = 0
        for _ in range(count):
            z += int.from_bytes(raw[pos:pos+13], "little")
            pos += 13
            ordinates.append(t0 + z * 2.0**-101)
        blocks.append((t0, t1, nt0, nt1, count))
    if pos != len(raw):
        raise ValueError(f"{path}: {len(raw)-pos} trailing bytes after declared blocks")
    arr = np.asarray(ordinates, dtype=np.float64)
    if not np.all(np.isfinite(arr)) or not np.all(np.diff(arr) > 0):
        raise ValueError(f"{path}: ordinates are not finite and strictly increasing")
    for a, b in zip(blocks, blocks[1:]):
        if a[3] != b[2] or a[1] != b[0]:
            raise ValueError(f"{path}: non-contiguous block boundary")
    if sum(x[4] for x in blocks) != len(arr):
        raise ValueError(f"{path}: block count mismatch")
    return arr, blocks

def von_mangoldt(n):
    x, d = n, 2
    while d * d <= x:
        if x % d == 0:
            p = d
            while x % d == 0:
                x //= d
            return math.log(p) if x == 1 else 0.0
        d += 1 if d == 2 else 2
    return math.log(n) if n > 1 else 0.0

def load_odlyzko(path):
    with gzip.open(path, "rt") as f:
        arr = np.asarray([float(line.strip()) for line in f if line.strip()], dtype=np.float64)
    if len(arr) != 2_001_052 or not np.all(np.diff(arr) > 0):
        raise ValueError("Odlyzko input count/order validation failed")
    return arr

def landau_audit(gamma, cutoff_indices):
    ns = range(2, 101)
    lambdas = {n: von_mangoldt(n) for n in ns}
    results = []
    for idx, T in cutoff_indices:
        prime_rel, prime_abs_rem, nonpower_abs = [], [], []
        for n in ns:
            z = np.exp(1j * gamma[:idx+1] * math.log(n)).sum(dtype=np.complex128)
            S = math.sqrt(n) * z
            M = -(T / (2 * math.pi)) * lambdas[n]
            if lambdas[n] > 0:
                prime_rel.append(abs(S-M) / abs(M))
                prime_abs_rem.append(abs(S-M))
            else:
                nonpower_abs.append(abs(S))
        results.append({
            "T": T,
            "mean_prime_power_relative_error": float(np.mean(prime_rel)),
            "median_prime_power_relative_error": float(np.median(prime_rel)),
            "max_prime_power_relative_error": float(np.max(prime_rel)),
            "mean_prime_power_absolute_remainder": float(np.mean(prime_abs_rem)),
            "mean_non_prime_power_abs_sum": float(np.mean(nonpower_abs)),
            "max_non_prime_power_abs_sum": float(np.max(nonpower_abs)),
        })
    return results

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--odlyzko", required=True)
    args = ap.parse_args()
    arrays, block_meta, file_info = [], [], {}
    for name in ORDER:
        path = os.path.join(args.data_dir, name)
        md5, sha = hashes(path)
        if md5 != EXPECTED_MD5[name]:
            raise ValueError(f"{name}: MD5 mismatch: {md5}")
        arr, blocks = parse_lmfdb(path)
        arrays.append(arr); block_meta.append(blocks)
        file_info[name] = {
            "bytes": os.path.getsize(path), "md5": md5, "sha256": sha,
            "ordinates": len(arr), "first_index": blocks[0][2],
            "last_index_inclusive": blocks[-1][3]-1,
            "first_height_boundary": blocks[0][0],
            "last_height_boundary": blocks[-1][1]
        }
    for a, b in zip(block_meta, block_meta[1:]):
        if a[-1][3] != b[0][2] or a[-1][1] != b[0][0]:
            raise ValueError("Shard boundary discontinuity")
    lmfdb = np.concatenate(arrays)
    ody = load_odlyzko(args.odlyzko)
    if len(lmfdb) < len(ody):
        raise ValueError("LMFDB prefix does not cover the full Odlyzko table")
    delta = np.abs(lmfdb[:len(ody)] - ody)
    cutoff_indices = []
    for target in TARGET_HEIGHTS:
        idx = len(ody)-1 if target is None else int(np.searchsorted(ody, target, side="right")-1)
        cutoff_indices.append((idx, float(ody[idx])))
    report = {
        "files": file_info,
        "lmfdb_prefix_count": len(lmfdb),
        "lmfdb_first_ordinate": float(lmfdb[0]),
        "lmfdb_last_ordinate": float(lmfdb[-1]),
        "odlyzko_count": len(ody),
        "overlap_count": len(ody),
        "overlap_max_abs_difference": float(delta.max()),
        "overlap_mean_abs_difference": float(delta.mean()),
        "overlap_median_abs_difference": float(np.median(delta)),
        "overlap_within_1e-9": int(np.count_nonzero(delta <= 1e-9)),
        "overlap_within_2e-9": int(np.count_nonzero(delta <= 2e-9)),
        "overlap_within_4e-9": int(np.count_nonzero(delta <= 4e-9)),
        "landau_rh71_lmfdb": landau_audit(lmfdb[:len(ody)], cutoff_indices),
    }
    print(json.dumps(report, indent=2, sort_keys=True))

if __name__ == "__main__":
    main()

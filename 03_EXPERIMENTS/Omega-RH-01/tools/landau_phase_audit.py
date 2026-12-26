#!/usr/bin/env python3
"""Numerically audit the Landau prime-power signature in Odlyzko zero ordinates.

Requires: Python 3.10+, NumPy.
Input: Odlyzko zeros6.gz (one positive ordinate per line).
This is a numerical consistency check, not an RH test or proof.
"""
import argparse
import gzip
import json
import math
from pathlib import Path

import numpy as np


def von_mangoldt(n: int) -> float:
    """Lambda(n): log(p) for n=p^k, otherwise zero."""
    x = n
    p = None
    d = 2
    while d * d <= x:
        if x % d == 0:
            if p is not None:
                return 0.0
            p = d
            while x % d == 0:
                x //= d
        d += 1 if d == 2 else 2
    if x > 1:
        if p is not None:
            return 0.0
        p = x
    return math.log(p) if p is not None else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", type=Path, required=True)
    ap.add_argument("--max-n", type=int, default=100)
    ap.add_argument("--output", type=Path, default=Path("landau_phase_audit.json"))
    args = ap.parse_args()

    opener = gzip.open if str(args.input).endswith(".gz") else open
    with opener(args.input, "rt", encoding="ascii") as f:
        gamma = np.loadtxt(f, dtype=np.float64)

    if gamma.ndim != 1 or len(gamma) < 3:
        raise ValueError("Expected a one-dimensional list of ordinates")
    if not np.isfinite(gamma).all() or np.any(gamma <= 0) or np.any(np.diff(gamma) <= 0):
        raise ValueError("Ordinates must be finite, positive and strictly increasing")

    T = float(gamma[-1])
    L = math.log(T / (2 * math.pi))
    denom = L - 1.0
    rows = []
    for n in range(2, args.max_n + 1):
        z = np.exp(1j * math.log(n) * gamma).mean()
        lam = von_mangoldt(n)
        predicted = -lam / (math.sqrt(n) * denom)
        rows.append({
            "n": n,
            "von_mangoldt": lam,
            "prime_power": lam != 0.0,
            "mean_real": float(z.real),
            "mean_imag": float(z.imag),
            "resultant": float(abs(z)),
            "angle": float(np.angle(z)),
            "landau_normalized_prediction": predicted,
            "complex_abs_error": float(abs(z - predicted)),
        })

    pp = [r for r in rows if r["prime_power"]]
    other = [r for r in rows if not r["prime_power"]]
    residuals = [r["complex_abs_error"] for r in rows]
    summary = {
        "ordinate_count": int(len(gamma)),
        "first_ordinate": float(gamma[0]),
        "last_ordinate_T": T,
        "log_T_over_2pi": L,
        "riemann_von_mangoldt_count_approx": T / (2 * math.pi) * (L - 1) + 7 / 8,
        "n_range": [2, args.max_n],
        "prime_power_count": len(pp),
        "other_integer_count": len(other),
        "prime_power_mean_resultant": float(np.mean([r["resultant"] for r in pp])),
        "other_integer_mean_resultant": float(np.mean([r["resultant"] for r in other])),
        "other_integer_max_resultant": float(max(r["resultant"] for r in other)),
        "prime_power_mean_relative_error": float(np.mean([
            r["complex_abs_error"] / abs(r["landau_normalized_prediction"]) for r in pp
        ])),
        "prime_power_max_relative_error": float(max(
            r["complex_abs_error"] / abs(r["landau_normalized_prediction"]) for r in pp
        )),
        "all_integer_complex_rmse": float(math.sqrt(np.mean(np.square(residuals)))),
        "interpretation": (
            "Consistency with the RH-conditioned ordinates form of Landau's formula; "
            "not an RH proof and not an Omega-specific law."
        ),
    }
    args.output.write_text(json.dumps({"summary": summary, "rows": rows}, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

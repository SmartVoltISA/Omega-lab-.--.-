"""Reference implementation for the Ω joint-capacity experiment.

Model: shuffled unique undirected pairs; accept an edge only when both
endpoints are below the local degree cap and the global edge cap is not full.
No preferential attachment, weights, decay, or rewiring.
"""
from __future__ import annotations

import random
from statistics import mean, pstdev


def gini(values):
    values = sorted(values)
    n = len(values)
    total = sum(values)
    if n == 0 or total == 0:
        return 0.0
    weighted = sum((i + 1) * x for i, x in enumerate(values))
    return 2 * weighted / (n * total) - (n + 1) / n


def run_once(n: int, local_cap: int, global_cap: int, seed: int):
    rng = random.Random(seed)
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    rng.shuffle(pairs)

    degree = [0] * n
    edges = 0
    for a, b in pairs:
        if edges >= global_cap:
            break
        if degree[a] < local_cap and degree[b] < local_cap:
            degree[a] += 1
            degree[b] += 1
            edges += 1

    isolated = sum(d == 0 for d in degree)
    at_cap = sum(d == local_cap for d in degree)
    return {
        "edges": edges,
        "degree_sd": pstdev(degree),
        "degree_gini": gini(degree),
        "max_degree": max(degree),
        "isolated": isolated,
        "at_local_cap": at_cap,
        "degree": degree,
    }


def experiment(n=60, caps=(2, 4, 6, 8),
               capacity_fractions=(0.25, 0.50, 0.75, 1.00, 1.25),
               runs=30):
    for cap in caps:
        local_capacity = n * cap // 2
        for fraction in capacity_fractions:
            global_cap = round(local_capacity * fraction)
            results = [
                run_once(n, cap, global_cap, seed)
                for seed in range(runs)
            ]
            avg_edges = mean(r["edges"] for r in results)
            avg_sd = mean(r["degree_sd"] for r in results)
            avg_gini = mean(r["degree_gini"] for r in results)
            avg_max = mean(r["max_degree"] for r in results)
            avg_isolated = mean(r["isolated"] for r in results)
            avg_at_cap = mean(r["at_local_cap"] for r in results)
            global_fill = avg_edges / global_cap if global_cap else 0.0
            local_fill = avg_edges / local_capacity if local_capacity else 0.0
            print(
                f"cap={cap:2d} K={global_cap:3d} "
                f"edges={avg_edges:8.4f} sd={avg_sd:7.4f} "
                f"gini={avg_gini:7.4f} max={avg_max:7.4f} "
                f"isolated={avg_isolated:7.4f} "
                f"at_cap={avg_at_cap:7.4f} "
                f"global_fill={global_fill:7.4f} "
                f"local_fill={local_fill:7.4f}"
            )


if __name__ == "__main__":
    experiment()

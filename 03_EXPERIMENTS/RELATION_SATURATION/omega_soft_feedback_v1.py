"""Ω soft-feedback experiment: degree-biased relation transfer.

A donor endpoint u is selected with weight (degree[u] + 1)**alpha.
A receiver w is selected with weight (cap - degree[w])**alpha.
One edge (u,v) is replaced by (w,v), preserving edge count and the
degree of v while moving one unit of degree from u to w.
"""
from __future__ import annotations
import random
from statistics import mean, pstdev


def gini(values):
    x = sorted(values)
    n = len(x)
    total = sum(x)
    if not total:
        return 0.0
    return 2 * sum((i + 1) * v for i, v in enumerate(x)) / (n * total) - (n + 1) / n


def degrees_of(n, edges):
    degree = [0] * n
    for a, b in edges:
        degree[a] += 1
        degree[b] += 1
    return degree


def component_count(n, edges):
    adj = [set() for _ in range(n)]
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    seen = set()
    count = 0
    for start in range(n):
        if start in seen:
            continue
        count += 1
        seen.add(start)
        stack = [start]
        while stack:
            u = stack.pop()
            for v in adj[u]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
    return count


def initial_graph(n=60, cap=4, m=90, seed=0):
    rng = random.Random(seed)
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    rng.shuffle(pairs)
    degree = [0] * n
    edges = set()
    for a, b in pairs:
        if len(edges) >= m:
            break
        if degree[a] < cap and degree[b] < cap:
            edges.add((a, b))
            degree[a] += 1
            degree[b] += 1
    if len(edges) != m:
        raise RuntimeError("Could not construct requested initial graph")
    return edges


def weighted_choice(items, weights, rng):
    total = sum(weights)
    r = rng.random() * total
    acc = 0.0
    for item, weight in zip(items, weights):
        acc += weight
        if acc >= r:
            return item
    return items[-1]


def transfer_once(n, edges, cap, alpha, rng, max_tries=100):
    degree = degrees_of(n, edges)
    donors = [u for u in range(n) if degree[u] > 0]
    receivers = [w for w in range(n) if degree[w] < cap]
    donor_weights = [(degree[u] + 1) ** alpha for u in donors]
    receiver_weights = [(cap - degree[w]) ** alpha for w in receivers]

    for _ in range(max_tries):
        u = weighted_choice(donors, donor_weights, rng)
        w = weighted_choice(receivers, receiver_weights, rng)
        if w == u:
            continue
        incident = [edge for edge in edges if u in edge]
        rng.shuffle(incident)
        for a, b in incident:
            v = b if a == u else a
            if w == v:
                continue
            new_edge = tuple(sorted((w, v)))
            if new_edge not in edges:
                edges.remove((a, b))
                edges.add(new_edge)
                return True
    return False


def measure(n, edges, cap):
    degree = degrees_of(n, edges)
    return {
        "edges": len(edges),
        "sd": pstdev(degree),
        "gini": gini(degree),
        "isolated": sum(d == 0 for d in degree),
        "components": component_count(n, edges),
        "min_degree": min(degree),
        "max_degree": max(degree),
        "histogram": {d: degree.count(d) for d in range(cap + 1)},
        "cap_ok": max(degree) <= cap,
    }


def run(seed, alpha, n=60, cap=4, m=90, moves=3000):
    edges = initial_graph(n, cap, m, seed)
    rng = random.Random(seed * 1000003 + int(alpha * 10000) + 77)
    successful = 0
    failed = 0
    for _ in range(moves):
        if transfer_once(n, edges, cap, alpha, rng):
            successful += 1
        else:
            failed += 1
    result = measure(n, edges, cap)
    result["successful_moves"] = successful
    result["failed_moves"] = failed
    assert result["edges"] == m
    assert result["cap_ok"]
    assert successful == moves
    return result


def main():
    alphas = (0, 0.1, 0.25, 0.5, 0.75, 1, 1.5, 2, 3, 4)
    runs = 50
    for alpha in alphas:
        results = [run(seed, alpha) for seed in range(runs)]
        print(
            alpha,
            "sd", mean(r["sd"] for r in results),
            "gini", mean(r["gini"] for r in results),
            "isolated", mean(r["isolated"] for r in results),
            "components", mean(r["components"] for r in results),
            "histogram", {
                d: mean(r["histogram"][d] for r in results)
                for d in range(5)
            },
        )


if __name__ == "__main__":
    main()

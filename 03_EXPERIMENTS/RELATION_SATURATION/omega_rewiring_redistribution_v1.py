"""Ω experiment: static vs random vs balancing relation transfer.

N=60, local degree cap=4, exactly 90 undirected simple edges.
Each seed starts from the same initial graph in all three policies.
Dynamic policies attempt 3,000 successful endpoint transfers.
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
    deg = [0] * n
    for a, b in edges:
        deg[a] += 1
        deg[b] += 1
    return deg


def components(n, edges):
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


def initial_graph(n, cap, m, seed):
    rng = random.Random(seed)
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    rng.shuffle(pairs)
    degree = [0] * n
    edges = set()
    for a, b in pairs:
        if len(edges) == m:
            break
        if degree[a] < cap and degree[b] < cap:
            edges.add((a, b))
            degree[a] += 1
            degree[b] += 1
    if len(edges) != m:
        raise RuntimeError("Initial graph did not reach requested edge count")
    return edges


def transfer_one(n, edges, cap, rng, policy):
    degree = degrees_of(n, edges)
    edge_list = list(edges)

    if policy == "random":
        donors = [u for u in range(n) if degree[u] > 0]
        receivers = [w for w in range(n) if degree[w] < cap]
        rng.shuffle(donors)
        rng.shuffle(receivers)
    elif policy == "balance":
        donors = sorted(
            (u for u in range(n) if degree[u] > 0),
            key=lambda u: (-degree[u], u),
        )
        receivers = sorted(
            (w for w in range(n) if degree[w] < cap),
            key=lambda w: (degree[w], w),
        )
    else:
        raise ValueError(policy)

    rng.shuffle(edge_list)
    for u in donors:
        incident = [edge for edge in edge_list if u in edge]
        rng.shuffle(incident)
        for a, b in incident:
            v = b if a == u else a
            for w in receivers:
                if w == u or w == v:
                    continue
                new_edge = tuple(sorted((w, v)))
                if new_edge not in edges:
                    edges.remove((a, b))
                    edges.add(new_edge)
                    return True
    return False


def measure(n, edges):
    degree = degrees_of(n, edges)
    return {
        "edges": len(edges),
        "degree_sd": pstdev(degree),
        "gini": gini(degree),
        "isolated": sum(d == 0 for d in degree),
        "components": components(n, edges),
        "max_degree": max(degree),
        "min_degree": min(degree),
        "degree_histogram": {d: degree.count(d) for d in range(5)},
        "max_cap_ok": max(degree) <= 4,
    }


def run(seed, n=60, cap=4, m=90, moves=3000):
    initial = initial_graph(n, cap, m, seed)
    results = {}
    for policy in ("static", "random", "balance"):
        edges = set(initial)
        rng = random.Random(seed * 100003 + {
            "static": 1, "random": 2, "balance": 3
        }[policy])
        successful = 0
        if policy != "static":
            for _ in range(moves):
                if transfer_one(n, edges, cap, rng, policy):
                    successful += 1
        result = measure(n, edges)
        result["successful_moves"] = successful
        results[policy] = result
    return results


def main():
    runs = [run(seed) for seed in range(50)]
    for policy in ("static", "random", "balance"):
        print("\n", policy)
        for key in (
            "edges", "degree_sd", "gini", "isolated",
            "components", "max_degree", "min_degree",
            "successful_moves",
        ):
            print(key, mean(r[policy][key] for r in runs))
        print("mean degree histogram", {
            d: mean(r[policy]["degree_histogram"][d] for r in runs)
            for d in range(5)
        })
        assert all(r[policy]["max_cap_ok"] for r in runs)
        assert all(r[policy]["edges"] == 90 for r in runs)


if __name__ == "__main__":
    main()

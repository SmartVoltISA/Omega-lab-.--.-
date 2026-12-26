"""Ω scale/capacity robustness experiment.

Grid:
N in {30, 60, 120}; local degree cap in {2, 4, 6};
global edge budget at 50% and 80% of N*cap/2;
alpha in {0, 1, 2, 3}; 20 seeds; 1,000 successful transfers.

Donor weight = (degree + 1)**alpha.
Receiver weight = (cap - degree)**alpha.
Transfer edge (u,v) -> (w,v), preserving total edge count and degree cap.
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


def component_count(n, adj):
    seen = [False] * n
    count = 0
    for start in range(n):
        if seen[start]:
            continue
        count += 1
        seen[start] = True
        stack = [start]
        while stack:
            u = stack.pop()
            for v in adj[u]:
                if not seen[v]:
                    seen[v] = True
                    stack.append(v)
    return count


def initial_graph(n, cap, m, seed):
    rng = random.Random(seed)
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    rng.shuffle(pairs)
    degree = [0] * n
    adj = [set() for _ in range(n)]
    edges = []
    for u, v in pairs:
        if len(edges) >= m:
            break
        if degree[u] < cap and degree[v] < cap:
            edges.append((u, v))
            adj[u].add(v)
            adj[v].add(u)
            degree[u] += 1
            degree[v] += 1
    if len(edges) != m:
        raise RuntimeError("Initial graph construction failed")
    return set(edges), adj, degree


def weighted_pick(items, weights, rng):
    r = rng.random() * sum(weights)
    acc = 0.0
    for item, weight in zip(items, weights):
        acc += weight
        if acc >= r:
            return item
    return items[-1]


def run_one(n, cap, density, alpha, seed, moves=1000):
    m = round((n * cap // 2) * density)
    edges, adj, degree = initial_graph(n, cap, m, seed)
    rng = random.Random(seed * 10000019 + int(alpha * 1000) + n * 31 + cap)
    success = 0
    attempts = 0
    max_attempts = moves * 100

    while success < moves and attempts < max_attempts:
        attempts += 1
        donors = [u for u in range(n) if degree[u] > 0]
        receivers = [w for w in range(n) if degree[w] < cap]
        if not donors or not receivers:
            break
        u = weighted_pick(donors, [(degree[x] + 1) ** alpha for x in donors], rng)
        w = weighted_pick(receivers, [(cap - degree[x]) ** alpha for x in receivers], rng)
        if u == w:
            continue

        neighbors = list(adj[u])
        rng.shuffle(neighbors)
        for v in neighbors:
            if v == w or v in adj[w]:
                continue
            old = (min(u, v), max(u, v))
            new = (min(w, v), max(w, v))
            if new in edges:
                continue
            edges.remove(old)
            edges.add(new)
            adj[u].remove(v)
            adj[v].remove(u)
            adj[w].add(v)
            adj[v].add(w)
            degree[u] -= 1
            degree[w] += 1
            success += 1
            break

    return {
        "n": n, "cap": cap, "density": density, "alpha": alpha,
        "seed": seed, "edges": len(edges), "moves_done": success,
        "move_completion": success / moves,
        "gini": gini(degree), "degree_sd": pstdev(degree),
        "isolated": sum(d == 0 for d in degree),
        "components": component_count(n, adj),
        "min_degree": min(degree), "max_degree": max(degree),
        "cap_respected": max(degree) <= cap,
    }


def experiment():
    rows = []
    for n in (30, 60, 120):
        for cap in (2, 4, 6):
            for density in (0.50, 0.80):
                for alpha in (0, 1, 2, 3):
                    for seed in range(20):
                        rows.append(run_one(n, cap, density, alpha, seed))
    assert len(rows) == 1440
    assert all(r["cap_respected"] for r in rows)
    assert all(r["move_completion"] == 1.0 for r in rows)
    for density in (0.50, 0.80):
        print("\nDensity:", density)
        for alpha in (0, 1, 2, 3):
            subset = [r for r in rows if r["density"] == density and r["alpha"] == alpha]
            print({
                "alpha": alpha,
                "mean_gini": mean(r["gini"] for r in subset),
                "mean_isolated": mean(r["isolated"] for r in subset),
                "mean_components": mean(r["components"] for r in subset),
                "single_component_runs": sum(r["components"] == 1 for r in subset),
                "runs": len(subset),
            })


if __name__ == "__main__":
    experiment()

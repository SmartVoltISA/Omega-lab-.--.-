#!/usr/bin/env python3
"""Ω Experiment 21: duration and criterion sensitivity.
Requires Python 3 and NumPy. Outputs CSV of checkpoint metrics.
"""
import random
import numpy as np
import csv

N, CAP = 60, 4
M_VALUES = (78, 84, 90)
ALPHAS = (1.5, 1.8, 2.0)
SEEDS = 5
TOTAL_STEPS = 30_000
CHECKPOINTS = (15_000, 30_000)

def weighted_pick(items, weights, rng):
    x = rng.random() * sum(weights)
    acc = 0.0
    for item, weight in zip(items, weights):
        acc += weight
        if x <= acc:
            return item
    return items[-1]

def initialize(seed, m):
    rng = random.Random(seed)
    adj = [set() for _ in range(N)]
    pairs = [(u, v) for u in range(N) for v in range(u + 1, N)]
    rng.shuffle(pairs)
    edges = 0
    for u, v in pairs:
        if len(adj[u]) < CAP and len(adj[v]) < CAP:
            adj[u].add(v); adj[v].add(u); edges += 1
            if edges == m:
                break
    assert edges == m
    return adj

def gini(degrees):
    x = sorted(degrees)
    n, total = len(x), sum(x)
    return 0.0 if total == 0 else sum((2*i-n-1)*v for i,v in enumerate(x, 1))/(n*total)

def measure(adj):
    degrees = [len(a) for a in adj]
    seen, components = set(), 0
    for root in range(N):
        if root not in seen:
            components += 1
            stack = [root]; seen.add(root)
            while stack:
                u = stack.pop()
                for v in adj[u]:
                    if v not in seen:
                        seen.add(v); stack.append(v)
    matrix = np.zeros((N, N), dtype=float)
    for u in range(N):
        matrix[u, u] = degrees[u]
        for v in adj[u]:
            matrix[u, v] = -1.0
    lambda2 = float(np.linalg.eigvalsh(matrix)[1]) if components == 1 else 0.0
    return {
        "gini": gini(degrees),
        "components": components,
        "isolates": sum(d == 0 for d in degrees),
        "lambda2": max(0.0, lambda2),
        "edges": sum(degrees) // 2,
        "max_degree": max(degrees),
    }

def run_one(m, alpha, seed_index):
    seed = 202612270000 + int(alpha * 10) * 100000 + m * 100 + seed_index
    adj = initialize(seed, m)
    rng = random.Random(seed + 900001)
    records, successes, attempts = [], 0, 0
    while successes < TOTAL_STEPS and attempts < TOTAL_STEPS * 100:
        attempts += 1
        degrees = [len(a) for a in adj]
        donors = [u for u in range(N) if adj[u]]
        u = weighted_pick(donors, [(degrees[u] + 1) ** alpha for u in donors], rng)
        v = rng.choice(tuple(adj[u]))
        receivers = [w for w in range(N)
                     if w not in (u, v) and degrees[w] < CAP and w not in adj[v]]
        if not receivers:
            continue
        w = weighted_pick(receivers, [(CAP - degrees[w]) ** alpha for w in receivers], rng)
        adj[u].remove(v); adj[v].remove(u)
        adj[w].add(v); adj[v].add(w)
        successes += 1
        if successes in CHECKPOINTS:
            row = {"M": m, "alpha": alpha, "seed": seed_index,
                   "step": successes, **measure(adj)}
            assert row["edges"] == m and row["max_degree"] <= CAP
            records.append(row)
    if successes != TOTAL_STEPS:
        raise RuntimeError(f"Only {successes} successful rewires")
    return records

def main():
    rows = []
    for m in M_VALUES:
        for alpha in ALPHAS:
            for seed in range(SEEDS):
                rows.extend(run_one(m, alpha, seed))
    assert len(rows) == 90
    with open("omega_experiment21_results.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)
    print("trajectories=45 checkpoints=90 successful_rewires=1350000")
    print("Saved omega_experiment21_results.csv")

if __name__ == "__main__":
    main()

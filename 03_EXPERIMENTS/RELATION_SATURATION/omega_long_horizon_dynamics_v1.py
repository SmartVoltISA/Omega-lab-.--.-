#!/usr/bin/env python3
"""Reproduction harness for Ω Experiment 17 (long-horizon rewiring).

Requires: networkx, numpy.
The script reproduces the documented 18-trajectory protocol and prints
checkpoint metrics. The archived report contains the observed run results.
"""
import random
import statistics
import networkx as nx

N, CAP, M = 60, 4, 96
ALPHAS = (0.0, 2.0)
KINDS = ("balanced", "centralized", "fragmented")
SEEDS_PER_CONDITION = 3
CHECKPOINTS = (0, 20_000, 50_000, 100_000)

def gini(values):
    x = sorted(values)
    n, total = len(x), sum(x)
    return 0.0 if total == 0 else sum((2*i-n-1)*v for i, v in enumerate(x, 1))/(n*total)

def weighted_choice(items, weights, rng):
    total = sum(weights)
    if total <= 0:
        return rng.choice(items)
    point, acc = rng.random()*total, 0.0
    for item, weight in zip(items, weights):
        acc += weight
        if point <= acc:
            return item
    return items[-1]

def build_initial(seed, kind):
    rng = random.Random(seed)
    g = nx.Graph()
    g.add_nodes_from(range(N))
    if kind == "fragmented":
        groups = [list(range(0, 20)), list(range(20, 40)), list(range(40, 60))]
        targets = [M//3]*3
        for i in range(M % 3):
            targets[i] += 1
        for group, target in zip(groups, targets):
            pairs = [(u, v) for i, u in enumerate(group) for v in group[i+1:]]
            rng.shuffle(pairs)
            added = 0
            for u, v in pairs:
                if added >= target:
                    break
                if g.degree(u) < CAP and g.degree(v) < CAP:
                    g.add_edge(u, v)
                    added += 1
    elif kind == "balanced":
        pairs = [(u, v) for u in range(N) for v in range(u+1, N)]
        rng.shuffle(pairs)
        for u, v in pairs:
            if g.number_of_edges() == M:
                break
            if g.degree(u) < CAP and g.degree(v) < CAP:
                g.add_edge(u, v)
    elif kind == "centralized":
        tries = 0
        while g.number_of_edges() < M and tries < 250_000:
            tries += 1
            nodes = list(range(N))
            u = weighted_choice(nodes, [(g.degree(x)+1)**1.5 for x in nodes], rng)
            candidates = [v for v in nodes if v != u and g.degree(u) < CAP
                          and g.degree(v) < CAP and not g.has_edge(u, v)]
            if candidates:
                v = weighted_choice(candidates, [(g.degree(x)+1)**1.5 for x in candidates], rng)
                g.add_edge(u, v)
    else:
        raise ValueError(kind)
    if g.number_of_edges() < M:
        pairs = [(u, v) for u in range(N) for v in range(u+1, N) if not g.has_edge(u, v)]
        rng.shuffle(pairs)
        for u, v in pairs:
            if g.number_of_edges() == M:
                break
            if g.degree(u) < CAP and g.degree(v) < CAP:
                g.add_edge(u, v)
    assert g.number_of_edges() == M
    return g

def rewiring_step(g, alpha, rng):
    degrees = dict(g.degree())
    donors = [u for u in range(N) if degrees[u] > 0]
    if not donors:
        return False
    u = weighted_choice(donors, [(degrees[u]+1)**alpha for u in donors], rng)
    v = rng.choice(list(g.neighbors(u)))
    receivers = [w for w in range(N) if w not in (u, v)
                 and degrees[w] < CAP and not g.has_edge(w, v)]
    if not receivers:
        return False
    w = weighted_choice(receivers, [(CAP-degrees[w])**alpha for w in receivers], rng)
    g.remove_edge(u, v)
    g.add_edge(w, v)
    return True

def measure(g):
    degrees = [g.degree(i) for i in range(N)]
    components = list(nx.connected_components(g))
    largest = max(map(len, components))
    lap = nx.laplacian_matrix(g).toarray()
    eigenvalues = sorted(float(x) for x in __import__("numpy").linalg.eigvalsh(lap))
    return {
        "edges": g.number_of_edges(),
        "gini": gini(degrees),
        "isolated": sum(d == 0 for d in degrees),
        "components": len(components),
        "largest_component": largest,
        "lambda2": eigenvalues[1] if len(eigenvalues) > 1 else 0.0,
        "modularity": nx.algorithms.community.modularity(g, list(nx.community.greedy_modularity_communities(g))),
        "assortativity": nx.degree_assortativity_coefficient(g),
        "degree_histogram": {d: degrees.count(d) for d in range(CAP+1)},
        "max_degree": max(degrees),
    }

def run_one(kind, alpha, seed):
    g = build_initial(seed, kind)
    records = []
    target = CHECKPOINTS[0]
    records.append({"kind": kind, "alpha": alpha, "seed": seed,
                    "step": 0, **measure(g)})
    successful = 0
    attempts = 0
    next_checkpoint = 1
    while successful < CHECKPOINTS[-1]:
        attempts += 1
        if attempts > CHECKPOINTS[-1] * 100:
            raise RuntimeError("Could not complete requested successful rewires")
        if rewiring_step(g, alpha, random.Random(seed * 1_000_003 + attempts)):
            successful += 1
        if next_checkpoint < len(CHECKPOINTS) and successful == CHECKPOINTS[next_checkpoint]:
            records.append({"kind": kind, "alpha": alpha, "seed": seed,
                            "step": successful, **measure(g)})
            next_checkpoint += 1
    assert g.number_of_nodes() == N and g.number_of_edges() == M
    assert max(dict(g.degree()).values()) <= CAP
    return records

def main():
    all_records = []
    for alpha in ALPHAS:
        for kind in KINDS:
            for seed_index in range(SEEDS_PER_CONDITION):
                seed = 170000 + int(alpha*1000) + KINDS.index(kind)*100 + seed_index
                all_records.extend(run_one(kind, alpha, seed))
    assert len(all_records) == 18 * len(CHECKPOINTS)
    for alpha in ALPHAS:
        print(f"\nalpha={alpha}")
        for kind in KINDS:
            for step in CHECKPOINTS:
                rows = [r for r in all_records if r["alpha"] == alpha
                        and r["kind"] == kind and r["step"] == step]
                print(kind, step, {
                    key: round(statistics.mean(r[key] for r in rows), 5)
                    for key in ("gini", "isolated", "components",
                                "largest_component", "lambda2", "modularity",
                                "assortativity")
                })
    print("\nPASS: 18 trajectories; 100,000 successful rewires each; "
          "60 nodes, 96 edges, degree cap 4 maintained.")

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Ω Experiment 18: time-series regime stability and topology recovery.

Dependencies: numpy, pandas, networkx.
Protocol: N=60, CAP=4, M=96; alpha in {0,2}; three initial classes;
10 seeds each; 20,000 successful baseline rewirings; samples every 200.
Perturbation: remove 10% edges, refill legally to M, then 5,000 rewires.
"""
import random
import statistics
import numpy as np
import pandas as pd
import networkx as nx

N, CAP, M = 60, 4, 96
ALPHAS = (0.0, 2.0)
KINDS = ("balanced", "centralized", "fragmented")
SEEDS = 10
TOTAL_STEPS, INTERVAL, RECOVERY_STEPS = 20_000, 200, 5_000
REGIME_GINI, REGIME_L2 = 0.13, 0.15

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
        groups = [list(range(0,20)), list(range(20,40)), list(range(40,60))]
        targets = [M//3]*3
        for i in range(M % 3):
            targets[i] += 1
        for group, target in zip(groups, targets):
            pairs = [(u,v) for i,u in enumerate(group) for v in group[i+1:]]
            rng.shuffle(pairs)
            added = 0
            for u,v in pairs:
                if added >= target:
                    break
                if g.degree(u) < CAP and g.degree(v) < CAP:
                    g.add_edge(u,v)
                    added += 1
    elif kind == "balanced":
        pairs = [(u,v) for u in range(N) for v in range(u+1,N)]
        rng.shuffle(pairs)
        for u,v in pairs:
            if g.number_of_edges() >= M:
                break
            if g.degree(u) < CAP and g.degree(v) < CAP:
                g.add_edge(u,v)
    elif kind == "centralized":
        tries = 0
        while g.number_of_edges() < M and tries < 300_000:
            tries += 1
            nodes = list(range(N))
            u = weighted_choice(nodes, [(g.degree(x)+1)**1.5 for x in nodes], rng)
            candidates = [v for v in nodes if v != u and g.degree(u) < CAP
                          and g.degree(v) < CAP and not g.has_edge(u,v)]
            if candidates:
                v = weighted_choice(candidates, [(g.degree(x)+1)**1.5 for x in candidates], rng)
                g.add_edge(u,v)
    else:
        raise ValueError(kind)
    if g.number_of_edges() < M:
        pairs = [(u,v) for u in range(N) for v in range(u+1,N) if not g.has_edge(u,v)]
        rng.shuffle(pairs)
        for u,v in pairs:
            if g.number_of_edges() >= M:
                break
            if g.degree(u) < CAP and g.degree(v) < CAP:
                g.add_edge(u,v)
    assert g.number_of_edges() == M
    assert max(dict(g.degree()).values()) <= CAP
    return g

def rewire_step(g, alpha, rng):
    degrees = dict(g.degree())
    donors = [u for u in range(N) if degrees[u] > 0]
    u = weighted_choice(donors, [(degrees[u]+1)**alpha for u in donors], rng)
    v = rng.choice(list(g.neighbors(u)))
    receivers = [w for w in range(N) if w not in (u,v)
                 and degrees[w] < CAP and not g.has_edge(w,v)]
    if not receivers:
        return False
    w = weighted_choice(receivers, [(CAP-degrees[w])**alpha for w in receivers], rng)
    g.remove_edge(u,v)
    g.add_edge(w,v)
    return True

def measure(g):
    degrees = [g.degree(i) for i in range(N)]
    components = nx.number_connected_components(g)
    eig = np.linalg.eigvalsh(nx.laplacian_matrix(g).toarray())
    l2 = float(eig[1])
    return {
        "edges": g.number_of_edges(),
        "gini": gini(degrees),
        "isolated": sum(d == 0 for d in degrees),
        "components": components,
        "lambda2": l2,
        "max_degree": max(degrees),
    }

def regime(m):
    return int(m["components"] == 1 and m["isolated"] == 0
               and m["gini"] <= REGIME_GINI and m["lambda2"] >= REGIME_L2)

def acf1(x):
    x = np.asarray(x, dtype=float)
    if len(x) < 3 or np.std(x) == 0:
        return float("nan")
    return float(np.corrcoef(x[:-1], x[1:])[0,1])

def integrated_acf_time(x, max_lag=100):
    x = np.asarray(x, dtype=float)
    if len(x) < 4 or np.std(x) == 0:
        return float("nan")
    x = x - x.mean()
    denom = np.dot(x, x)
    if denom == 0:
        return float("nan")
    positive = []
    for lag in range(1, min(max_lag, len(x)-1)+1):
        rho = float(np.dot(x[:-lag], x[lag:]) / denom)
        if rho <= 0:
            break
        positive.append(rho)
    return float(1 + 2*sum(positive))

def run_one(kind, alpha, seed):
    g = build_initial(seed, kind)
    rng = random.Random(seed + 998877)
    rows = []
    def record(step, phase):
        m = measure(g)
        rows.append({"step": step, "phase": phase, **m, "regime": regime(m)})
    record(0, "baseline")
    successful = attempts = 0
    while successful < TOTAL_STEPS:
        attempts += 1
        if attempts > TOTAL_STEPS*100:
            raise RuntimeError("baseline attempt limit")
        if rewire_step(g, alpha, rng):
            successful += 1
            if successful % INTERVAL == 0:
                record(successful, "baseline")
    # Controlled topology perturbation: remove 10% and refill randomly to M.
    edges = list(g.edges())
    rng.shuffle(edges)
    for edge in edges[:int(0.10*M)]:
        g.remove_edge(*edge)
    pairs = [(u,v) for u in range(N) for v in range(u+1,N) if not g.has_edge(u,v)]
    rng.shuffle(pairs)
    for u,v in pairs:
        if g.number_of_edges() >= M:
            break
        if g.degree(u) < CAP and g.degree(v) < CAP:
            g.add_edge(u,v)
    assert g.number_of_edges() == M
    assert max(dict(g.degree()).values()) <= CAP
    record(TOTAL_STEPS, "post_perturb")
    successful = attempts = 0
    while successful < RECOVERY_STEPS:
        attempts += 1
        if attempts > RECOVERY_STEPS*100:
            raise RuntimeError("recovery attempt limit")
        if rewire_step(g, alpha, rng):
            successful += 1
            if successful % INTERVAL == 0:
                record(TOTAL_STEPS+successful, "recovery")
    assert g.number_of_edges() == M
    assert max(dict(g.degree()).values()) <= CAP
    return rows

def main():
    all_rows = []
    for alpha in ALPHAS:
        for kind in KINDS:
            for s in range(SEEDS):
                seed = 180000 + int(alpha*1000) + KINDS.index(kind)*100 + s
                all_rows.extend(dict(r, alpha=alpha, kind=kind, seed=s)
                                for r in run_one(kind, alpha, seed))
    df = pd.DataFrame(all_rows)
    baseline = df[df.phase == "baseline"]
    assert len(baseline) == 60*101
    assert len(df) == 7620
    assert (df.edges == M).all()
    assert (df.max_degree <= CAP).all()
    print("ENDPOINT SUMMARY")
    print(baseline[baseline.step == TOTAL_STEPS].groupby(["alpha","kind"])
          [["gini","components","isolated","lambda2","regime"]].mean().round(4))
    print("\nTIME-SERIES SUMMARY")
    rows = []
    for (alpha,kind,seed), group in baseline.groupby(["alpha","kind","seed"]):
        group = group.sort_values("step")
        rows.append({
            "alpha":alpha, "kind":kind, "seed":seed,
            "gini_acf1":acf1(group.gini),
            "gini_tau_int":integrated_acf_time(group.gini),
            "lambda2_acf1":acf1(group.lambda2),
            "lambda2_tau_int":integrated_acf_time(group.lambda2),
            "regime_occupancy":group.regime.mean()
        })
    print(pd.DataFrame(rows).groupby(["alpha","kind"]).mean(numeric_only=True).round(4))
    print("\nPASS: 60 trajectories, 1.2m baseline successful rewires, "
          "7,620 records, edge counts and degree caps verified.")

if __name__ == "__main__":
    main()

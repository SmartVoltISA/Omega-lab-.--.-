#!/usr/bin/env python3
"""Ω Experiment 19: feedback strength x resource x damage tolerance.

Dependencies: numpy, pandas.
Compact adjacency-set implementation to keep the simulation fast.

Protocol:
N=60, degree cap=4; alpha={0,.5,1,1.5,2,3};
M={48,72,96,108}; 3 seeds per condition.
Baseline 1,500 successful rewires; damage={0,.1,.3,.5};
two modes (restore edge count vs permanent edge loss);
500 successful recovery rewires per case.
"""
import random
import numpy as np
import pandas as pd

N, CAP = 60, 4
ALPHAS = [0.0, 0.5, 1.0, 1.5, 2.0, 3.0]
RESOURCE_LEVELS = [48, 72, 96, 108]
DAMAGE_LEVELS = [0.0, 0.10, 0.30, 0.50]
SEEDS, BASE_STEPS, RECOVERY_STEPS = 3, 1500, 500
REGIME_GINI, REGIME_L2 = 0.15, 0.05

def gini(values):
    x = sorted(values)
    n, total = len(x), sum(x)
    return 0.0 if total == 0 else sum((2*i-n-1)*v for i,v in enumerate(x,1))/(n*total)

def weighted_pick(items, weights, rng):
    total = sum(weights)
    if total <= 0:
        return rng.choice(items)
    point, acc = rng.random()*total, 0.0
    for item, weight in zip(items, weights):
        acc += weight
        if point <= acc:
            return item
    return items[-1]

class Graph:
    def __init__(self):
        self.adj = [set() for _ in range(N)]
    def add(self, u, v):
        self.adj[u].add(v); self.adj[v].add(u)
    def remove(self, u, v):
        self.adj[u].remove(v); self.adj[v].remove(u)
    def edges(self):
        return [(u,v) for u in range(N) for v in self.adj[u] if u < v]
    def degrees(self):
        return [len(a) for a in self.adj]
    def copy(self):
        h = Graph(); h.adj = [set(a) for a in self.adj]; return h
    def components(self):
        seen, count = set(), 0
        for start in range(N):
            if start not in seen:
                count += 1; seen.add(start); stack = [start]
                while stack:
                    u = stack.pop()
                    for v in self.adj[u]:
                        if v not in seen:
                            seen.add(v); stack.append(v)
        return count

def build(seed, m):
    rng = random.Random(seed); g = Graph()
    pairs = [(u,v) for u in range(N) for v in range(u+1,N)]
    rng.shuffle(pairs)
    for u,v in pairs:
        if len(g.edges()) >= m: break
        if len(g.adj[u]) < CAP and len(g.adj[v]) < CAP: g.add(u,v)
    assert len(g.edges()) == m
    return g

def step(g, alpha, rng):
    degree = g.degrees()
    donors = [u for u,d in enumerate(degree) if d > 0]
    if not donors: return False
    u = weighted_pick(donors, [(degree[u]+1)**alpha for u in donors], rng)
    v = rng.choice(tuple(g.adj[u]))
    receivers = [w for w in range(N) if w not in (u,v)
                 and degree[w] < CAP and w not in g.adj[v]]
    if not receivers: return False
    w = weighted_pick(receivers, [(CAP-degree[w])**alpha for w in receivers], rng)
    g.remove(u,v); g.add(w,v)
    return True

def evolve(g, alpha, steps, rng):
    done = attempts = 0
    while done < steps and attempts < steps*100:
        attempts += 1
        if step(g, alpha, rng): done += 1
    return done

def measure(g):
    degree = g.degrees()
    adjacency = np.zeros((N,N))
    for u in range(N):
        for v in g.adj[u]: adjacency[u,v] = 1.0
    eigenvalues = np.linalg.eigvalsh(np.diag(degree)-adjacency)
    components = g.components()
    isolated = sum(d == 0 for d in degree)
    inequality = gini(degree)
    lambda2 = float(eigenvalues[1])
    return {
        "edges": len(g.edges()), "gini": inequality, "isolated": isolated,
        "components": components, "lambda2": lambda2,
        "max_degree": max(degree),
        "regime": int(components == 1 and isolated == 0
                      and inequality <= REGIME_GINI and lambda2 >= REGIME_L2)
    }

def damage(g, fraction, refill, rng):
    h = g.copy(); edges = h.edges(); rng.shuffle(edges)
    target = len(edges) - int(round(len(edges)*fraction))
    for u,v in edges[:len(edges)-target]: h.remove(u,v)
    if refill:
        pairs = [(u,v) for u in range(N) for v in range(u+1,N) if v not in h.adj[u]]
        rng.shuffle(pairs)
        for u,v in pairs:
            if len(h.edges()) >= len(edges): break
            if len(h.adj[u]) < CAP and len(h.adj[v]) < CAP: h.add(u,v)
    return h

def main():
    baseline, recovery = [], []
    for ai, alpha in enumerate(ALPHAS):
        for m in RESOURCE_LEVELS:
            for seed_index in range(SEEDS):
                seed = 190000 + ai*10000 + m*17 + seed_index
                graph = build(seed, m)
                completed = evolve(graph, alpha, BASE_STEPS, random.Random(seed+1))
                baseline.append({"alpha":alpha, "M":m, "seed":seed_index,
                                 "completed":completed, **measure(graph)})
                for fraction in DAMAGE_LEVELS:
                    for mode, refill in [
                        ("topology_fixed_resource", True),
                        ("permanent_resource_loss", False)
                    ]:
                        damaged = damage(
                            graph, fraction, refill,
                            random.Random(seed+int(fraction*1000)+(11 if refill else 23))
                        )
                        before = measure(damaged)
                        recovered = evolve(
                            damaged, alpha, RECOVERY_STEPS,
                            random.Random(seed+5000+int(fraction*1000)+(31 if refill else 47))
                        )
                        after = measure(damaged)
                        recovery.append({
                            "alpha":alpha, "M_initial":m, "damage":fraction,
                            "mode":mode, "seed":seed_index, "completed":recovered,
                            "edges_after_damage":before["edges"],
                            "gini_before":before["gini"],
                            "components_before":before["components"],
                            "lambda2_before":before["lambda2"],
                            "gini_after":after["gini"],
                            "isolated_after":after["isolated"],
                            "components_after":after["components"],
                            "lambda2_after":after["lambda2"],
                            "regime_after":after["regime"],
                            "max_degree_after":after["max_degree"]
                        })
    bdf, rdf = pd.DataFrame(baseline), pd.DataFrame(recovery)
    assert len(bdf) == 72 and len(rdf) == 576
    assert (bdf.completed == BASE_STEPS).all()
    assert (rdf.completed == RECOVERY_STEPS).all()
    assert (bdf.edges == bdf.M).all()
    assert (rdf.max_degree_after <= CAP).all()
    print("BASELINE")
    print(bdf.groupby(["alpha","M"])[
        ["gini","components","isolated","lambda2","regime"]
    ].mean().round(4))
    for mode in ["topology_fixed_resource","permanent_resource_loss"]:
        print("\nREGIME RATE:", mode)
        subset = rdf[rdf["mode"] == mode]
        print(subset.groupby(["alpha","M_initial","damage"])["regime_after"]
              .mean().unstack("damage").round(3))
    print("\nPASS: 72 baseline + 576 recovery runs; 396,000 successful rewires.")

if __name__ == "__main__":
    main()

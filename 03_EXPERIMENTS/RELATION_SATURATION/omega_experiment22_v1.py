#!/usr/bin/env python3
"""Ω Experiment 22 reproducibility harness.
N=60, CAP=4; M={78,84,90}; alpha={1.5,1.8,2.0};
30 seeds/cell; 30,000 successful rewirings; sample every 1,000.
Requires NumPy.
"""
import random, csv
import numpy as np

N, CAP = 60, 4
M_VALUES = (78, 84, 90)
ALPHAS = (1.5, 1.8, 2.0)
SEEDS, STEPS, INTERVAL = 30, 30_000, 1_000
GINI_LIMIT, L2_LIMIT = 0.15, 0.05

def gini(values):
    x = sorted(values); n = len(x); total = sum(x)
    return 0.0 if total == 0 else sum((2*i-n-1)*v for i,v in enumerate(x,1))/(n*total)

def initialize(seed, m):
    rng = random.Random(seed)
    adj = [set() for _ in range(N)]
    pairs = [(u,v) for u in range(N) for v in range(u+1,N)]
    rng.shuffle(pairs)
    edges = 0
    for u,v in pairs:
        if len(adj[u]) < CAP and len(adj[v]) < CAP:
            adj[u].add(v); adj[v].add(u); edges += 1
            if edges == m: break
    if edges != m: raise RuntimeError("Initialization failed")
    return adj

def measure(adj):
    degrees = [len(a) for a in adj]
    seen, comp = set(), 0
    for root in range(N):
        if root not in seen:
            comp += 1; seen.add(root); stack = [root]
            while stack:
                u = stack.pop()
                for v in adj[u]:
                    if v not in seen:
                        seen.add(v); stack.append(v)
    isolates = sum(d == 0 for d in degrees)
    if comp == 1:
        lap = np.diag(np.asarray(degrees, dtype=float))
        for u in range(N):
            for v in adj[u]: lap[u,v] = -1.0
        lambda2 = max(0.0, float(np.linalg.eigvalsh(lap)[1]))
    else:
        lambda2 = 0.0
    gi = gini(degrees)
    regime = int(comp == 1 and isolates == 0 and gi <= GINI_LIMIT and lambda2 >= L2_LIMIT)
    return gi, comp, isolates, max(degrees), lambda2, regime

def run_one(m, alpha, seed_index):
    seed = 202612280000 + int(alpha*10)*100000 + m*100 + seed_index
    adj = initialize(seed, m)
    rng = random.Random(seed + 900001)
    successful = attempts = 0
    rows = []
    while successful < STEPS and attempts < STEPS*100:
        attempts += 1
        degrees = [len(a) for a in adj]
        donors = [u for u in range(N) if adj[u]]
        u = rng.choices(donors, weights=[(degrees[u]+1)**alpha for u in donors], k=1)[0]
        v = rng.choice(tuple(adj[u]))
        receivers = [w for w in range(N) if w not in (u,v)
                     and degrees[w] < CAP and w not in adj[v]]
        if not receivers: continue
        w = rng.choices(receivers, weights=[(CAP-degrees[w])**alpha for w in receivers], k=1)[0]
        adj[u].remove(v); adj[v].remove(u)
        adj[w].add(v); adj[v].add(w)
        successful += 1
        if successful % INTERVAL == 0:
            gi, comp, iso, maxd, l2, regime = measure(adj)
            rows.append({"M":m,"alpha":alpha,"seed":seed_index,"step":successful,
                         "gini":gi,"components":comp,"isolates":iso,
                         "max_degree":maxd,"lambda2":l2,"regime":regime})
    if successful != STEPS: raise RuntimeError("Trajectory incomplete")
    assert sum(map(len,adj))//2 == m
    assert max(map(len,adj)) <= CAP
    return rows

def main():
    rows = []
    for m in M_VALUES:
        for alpha in ALPHAS:
            for seed_i in range(SEEDS):
                rows.extend(run_one(m,alpha,seed_i))
    assert len(rows) == 8100
    with open("omega_experiment22_timeseries.csv","w",newline="") as f:
        writer = csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)
    print("trajectories=270 checkpoints=8100 successful_rewires=8100000")

if __name__ == "__main__":
    main()

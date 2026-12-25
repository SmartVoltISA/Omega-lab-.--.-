"""Ω-INFO-02 reproducible toy-network experiment.
Requirements: Python 3.10+, numpy, pandas.
This is an abstract graph model, NOT an atomic/quantum-physics simulation.
Run: python omega_info_02.py
"""
import numpy as np
import pandas as pd

def largest_component(n, edges):
    adj = [[] for _ in range(n)]
    for (i, j), weight in edges.items():
        if weight > 0.05:
            adj[i].append(j); adj[j].append(i)
    seen, best = set(), 0
    for start in range(n):
        if start in seen:
            continue
        stack = [start]; seen.add(start); size = 0
        while stack:
            u = stack.pop(); size += 1
            for v in adj[u]:
                if v not in seen:
                    seen.add(v); stack.append(v)
        best = max(best, size)
    return best / n

def simulate(seed, mode, p0, n=40, steps=90, dim=4, attempts=35, adapt=0.08):
    rng = np.random.default_rng(seed)
    state = rng.normal(size=(n, dim))
    state /= np.linalg.norm(state, axis=1, keepdims=True)
    edges = {}

    def phase(count):
        nonlocal state, edges
        for _ in range(count):
            pairs = rng.integers(0, n, size=(attempts, 2))
            for i, j in pairs:
                if i == j:
                    continue
                if mode == "N0":
                    # Matched expected interaction factor for random unit vectors in this setup.
                    factor = 0.625
                else:
                    compatibility = (1 + np.dot(state[i], state[j])) / 2
                    factor = 0.25 + 0.75 * compatibility
                if rng.random() < p0 * factor:
                    key = (min(i, j), max(i, j))
                    edges[key] = min(1.0, edges.get(key, 0.0) + 0.15)
                    if mode == "C":
                        si, sj = state[i].copy(), state[j].copy()
                        state[i] = (1 - adapt) * si + adapt * sj
                        state[j] = (1 - adapt) * sj + adapt * si
                        state[i] /= np.linalg.norm(state[i])
                        state[j] /= np.linalg.norm(state[j])
            for key in list(edges):
                edges[key] *= 0.999
                if edges[key] < 0.05:
                    del edges[key]

    phase(steps)
    before = largest_component(n, edges)
    edge_count = len(edges)
    keys = list(edges); rng.shuffle(keys)
    for key in keys[:int(0.2 * len(keys))]:
        edges.pop(key, None)
    damaged = largest_component(n, edges)
    phase(steps // 2)
    recovered = largest_component(n, edges)
    return before, damaged, recovered, edge_count

def simulate_adaptation(seed, adapt, p0=0.025, n=40, steps=120, dim=4, attempts=45):
    rng = np.random.default_rng(seed)
    state = rng.normal(size=(n, dim))
    state /= np.linalg.norm(state, axis=1, keepdims=True)
    edges = {}
    for _ in range(steps):
        for i, j in rng.integers(0, n, size=(attempts, 2)):
            if i == j:
                continue
            compatibility = (1 + np.dot(state[i], state[j])) / 2
            if rng.random() < p0 * (0.25 + 0.75 * compatibility):
                key = (min(i, j), max(i, j))
                edges[key] = min(1.0, edges.get(key, 0.0) + 0.15)
                if adapt > 0:
                    si, sj = state[i].copy(), state[j].copy()
                    state[i] = (1 - adapt) * si + adapt * sj
                    state[j] = (1 - adapt) * sj + adapt * si
                    state[i] /= np.linalg.norm(state[i])
                    state[j] /= np.linalg.norm(state[j])
        for key in list(edges):
            edges[key] *= 0.999
            if edges[key] < 0.05:
                del edges[key]
    linked_cosine = [np.dot(state[i], state[j]) for i, j in edges]
    pairs = rng.integers(0, n, size=(500, 2))
    random_cosine = [np.dot(state[i], state[j]) for i, j in pairs if i != j]
    before = largest_component(n, edges)
    keys = list(edges); rng.shuffle(keys)
    for key in keys[:int(0.2 * len(keys))]:
        edges.pop(key, None)
    damaged = largest_component(n, edges)
    return (len(edges), before, damaged,
            float(np.mean(linked_cosine)) if linked_cosine else float("nan"),
            float(np.mean(random_cosine)))

def main():
    rows = []
    for p0 in [0.008, 0.015, 0.025, 0.040]:
        for mode in ["B", "C", "N0"]:
            for rep in range(30):
                vals = simulate(5000 + rep, mode, p0)
                rows.append([p0, mode, rep, *vals])
    df = pd.DataFrame(rows, columns=[
        "p0", "mode", "rep", "largest_pre", "largest_damaged",
        "largest_recovered", "edges_pre"])
    df.to_csv("omega_info_02_main_raw.csv", index=False)
    print("\nMAIN EXPERIMENT MEAN / SD")
    print(df.groupby(["p0", "mode"]).agg(
        {c: ["mean", "std"] for c in
         ["largest_pre", "largest_damaged", "largest_recovered", "edges_pre"]}
    ).round(4))

    rows = []
    for adapt in [0.0, 0.02, 0.08, 0.20, 0.50]:
        for rep in range(30):
            vals = simulate_adaptation(9000 + rep, adapt)
            rows.append([adapt, rep, *vals])
    df2 = pd.DataFrame(rows, columns=[
        "adapt", "rep", "edges_after_damage", "largest_pre",
        "largest_after_damage", "linked_cosine", "random_cosine"])
    df2.to_csv("omega_info_02_adaptation_raw.csv", index=False)
    print("\nADAPTATION SWEEP MEAN / SD")
    print(df2.groupby("adapt").agg(
        {c: ["mean", "std"] for c in
         ["edges_after_damage", "largest_pre", "largest_after_damage",
          "linked_cosine", "random_cosine"]}
    ).round(4))

if __name__ == "__main__":
    main()

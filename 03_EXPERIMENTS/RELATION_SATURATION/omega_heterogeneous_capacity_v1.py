import numpy as np
import pandas as pd

def gini(values):
    x = np.asarray(values, dtype=float)
    if len(x) == 0 or x.sum() == 0:
        return 0.0
    x = np.sort(x)
    n = len(x)
    return float(2 * np.sum(np.arange(1, n + 1) * x) / (n * x.sum()) - (n + 1) / n)

def run(seed, heterogeneous, n=30, steps=3000):
    rng = np.random.default_rng(seed)
    if heterogeneous:
        caps = np.array([2,3,4,4,4,4,5,5,5,5,5,5,5,5,5,
                         5,5,5,5,5,5,5,6,6,6,6,6,7,8,9], dtype=int)
        rng.shuffle(caps)
    else:
        caps = np.full(n, 5, dtype=int)

    edges = {}
    adjacency = [set() for _ in range(n)]
    degree = np.zeros(n, dtype=int)
    accepted = rejected = expired = 0

    def add_edge(edge, strength):
        edges[edge] = strength
        a, b = edge
        adjacency[a].add(edge); adjacency[b].add(edge)
        degree[a] += 1; degree[b] += 1

    def remove_edge(edge):
        a, b = edge
        del edges[edge]
        adjacency[a].remove(edge); adjacency[b].remove(edge)
        degree[a] -= 1; degree[b] -= 1

    for _ in range(steps):
        for edge in list(edges):
            edges[edge] *= 0.998
            if edges[edge] < 0.015:
                remove_edge(edge)
                expired += 1

        a, b = map(int, rng.choice(n, 2, replace=False))
        edge = (min(a, b), max(a, b))
        if edge in edges:
            edges[edge] = min(1.0, edges[edge] + 0.08)
        elif degree[a] < caps[a] and degree[b] < caps[b]:
            add_edge(edge, 0.10)
            accepted += 1
        else:
            rejected += 1

    strengths = np.array(list(edges.values()), dtype=float)
    return {
        "seed": seed,
        "condition": "heterogeneous" if heterogeneous else "homogeneous",
        "edges": len(edges),
        "mean_degree": degree.mean(),
        "degree_sd": degree.std(),
        "degree_gini": gini(degree),
        "max_degree": int(degree.max()),
        "isolated": int((degree == 0).sum()),
        "mean_strength": strengths.mean() if len(strengths) else 0.0,
        "capacity_degree_corr": float(np.corrcoef(caps, degree)[0, 1])
            if np.std(caps) > 0 and np.std(degree) > 0 else 0.0,
        "accepted": accepted,
        "rejected": rejected,
        "expired": expired,
    }

if __name__ == "__main__":
    rows = [run(seed, hetero) for hetero in (False, True) for seed in range(50)]
    frame = pd.DataFrame(rows)
    print(frame.groupby("condition").agg(
        runs=("seed", "count"),
        edges=("edges", "mean"),
        mean_degree=("mean_degree", "mean"),
        degree_sd=("degree_sd", "mean"),
        degree_gini=("degree_gini", "mean"),
        max_degree=("max_degree", "mean"),
        isolated=("isolated", "mean"),
        mean_strength=("mean_strength", "mean"),
        capacity_degree_corr=("capacity_degree_corr", "mean"),
    ).to_string())

import numpy as np
import pandas as pd

def gini(values):
    x = np.sort(np.asarray(values, dtype=float))
    if len(x) == 0 or x.sum() == 0:
        return 0.0
    n = len(x)
    return float(2 * np.sum(np.arange(1, n + 1) * x) / (n * x.sum()) - (n + 1) / n)

def run(seed, preferential, n=30, steps=3000, capacity=75):
    rng = np.random.default_rng(seed)
    edges = {}
    degree = np.zeros(n, dtype=int)
    accepted = replaced = rejected = 0

    for _ in range(steps):
        for edge in list(edges):
            edges[edge] *= 0.998
            if edges[edge] < 0.015:
                del edges[edge]
                degree[edge[0]] -= 1
                degree[edge[1]] -= 1

        if preferential:
            p = degree.astype(float) + 1.0
            p /= p.sum()
            a = int(rng.choice(n, p=p))
            p_b = degree.astype(float) + 1.0
            p_b[a] = 0.0
            p_b /= p_b.sum()
            b = int(rng.choice(n, p=p_b))
        else:
            a, b = map(int, rng.choice(n, 2, replace=False))

        edge = (min(a, b), max(a, b))
        if edge in edges:
            edges[edge] = min(1.0, edges[edge] + 0.08)
        elif len(edges) < capacity:
            edges[edge] = 0.10
            degree[a] += 1
            degree[b] += 1
            accepted += 1
        else:
            weakest = min(edges, key=edges.get)
            if 0.10 > edges[weakest]:
                del edges[weakest]
                degree[weakest[0]] -= 1
                degree[weakest[1]] -= 1
                edges[edge] = 0.10
                degree[a] += 1
                degree[b] += 1
                accepted += 1
                replaced += 1
            else:
                rejected += 1

    return {
        "seed": seed,
        "condition": "preferential" if preferential else "uniform",
        "edges": len(edges),
        "mean_degree": degree.mean(),
        "degree_sd": degree.std(),
        "degree_gini": gini(degree),
        "max_degree": int(degree.max()),
        "isolated": int((degree == 0).sum()),
        "accepted": accepted,
        "replaced": replaced,
        "rejected": rejected,
    }

if __name__ == "__main__":
    data = [run(seed, pref) for pref in (False, True) for seed in range(50)]
    frame = pd.DataFrame(data)
    print(frame.groupby("condition").agg(
        runs=("seed", "count"),
        edges=("edges", "mean"),
        mean_degree=("mean_degree", "mean"),
        degree_sd=("degree_sd", "mean"),
        degree_gini=("degree_gini", "mean"),
        max_degree=("max_degree", "mean"),
        isolated=("isolated", "mean"),
        replaced=("replaced", "mean"),
        rejected=("rejected", "mean"),
    ).to_string())

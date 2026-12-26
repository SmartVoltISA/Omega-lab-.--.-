import numpy as np
import pandas as pd

def gini(values):
    x = np.sort(np.asarray(values, dtype=float))
    if len(x) == 0 or x.sum() == 0:
        return 0.0
    n = len(x)
    return float(2 * np.sum(np.arange(1, n + 1) * x) / (n * x.sum()) - (n + 1) / n)

def run(seed, alpha, n=30, steps=3000, capacity=75):
    rng = np.random.default_rng(seed)
    edges = {}
    degree = np.zeros(n, dtype=int)

    for _ in range(steps):
        for edge in list(edges):
            edges[edge] *= 0.998
            if edges[edge] < 0.015:
                del edges[edge]
                degree[edge[0]] -= 1
                degree[edge[1]] -= 1

        weights = (degree.astype(float) + 1.0) ** alpha
        p = weights / weights.sum()
        a = int(rng.choice(n, p=p))
        p_b = weights.copy()
        p_b[a] = 0.0
        p_b /= p_b.sum()
        b = int(rng.choice(n, p=p_b))

        edge = (min(a, b), max(a, b))
        if edge in edges:
            edges[edge] = min(1.0, edges[edge] + 0.08)
        elif len(edges) < capacity:
            edges[edge] = 0.10
            degree[a] += 1
            degree[b] += 1
        else:
            weakest = min(edges, key=edges.get)
            if 0.10 > edges[weakest]:
                del edges[weakest]
                degree[weakest[0]] -= 1
                degree[weakest[1]] -= 1
                edges[edge] = 0.10
                degree[a] += 1
                degree[b] += 1

    return {
        "seed": seed, "alpha": alpha, "edges": len(edges),
        "degree_sd": degree.std(), "degree_gini": gini(degree),
        "max_degree": int(degree.max()),
        "isolated": int((degree == 0).sum()),
    }

if __name__ == "__main__":
    alphas = [-0.5, 0.0, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0]
    frame = pd.DataFrame([run(seed, alpha) for alpha in alphas for seed in range(30)])
    print(frame.groupby("alpha").agg(
        runs=("seed", "count"), edges=("edges", "mean"),
        degree_sd=("degree_sd", "mean"),
        degree_gini=("degree_gini", "mean"),
        max_degree=("max_degree", "mean"),
        isolated=("isolated", "mean"),
    ).to_string())

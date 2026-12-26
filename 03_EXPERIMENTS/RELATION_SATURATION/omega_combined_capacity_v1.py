import numpy as np
import pandas as pd

def gini(values):
    x = np.asarray(values, dtype=float)
    if len(x) == 0 or x.sum() == 0:
        return 0.0
    xs = np.sort(x)
    n = len(xs)
    return float((2 * np.sum(np.arange(1, n + 1) * xs) / (n * xs.sum())) - (n + 1) / n)

def run_condition(n, local_cap, global_cap, seed):
    rng = np.random.default_rng(seed)
    pairs = np.array([(i, j) for i in range(n) for j in range(i + 1, n)], dtype=int)
    order = rng.permutation(len(pairs))
    degree = np.zeros(n, dtype=int)
    edges = 0
    rejected_local = 0
    for idx in order:
        if edges >= global_cap:
            break
        a, b = pairs[idx]
        if degree[a] >= local_cap or degree[b] >= local_cap:
            rejected_local += 1
            continue
        degree[a] += 1
        degree[b] += 1
        edges += 1
    local_max = n * local_cap // 2
    return {
        "N": n, "local_cap": local_cap, "global_cap": global_cap,
        "seed": seed, "edges": edges, "degree_mean": degree.mean(),
        "degree_sd": degree.std(), "degree_gini": gini(degree),
        "max_degree": int(degree.max()),
        "isolated": int((degree == 0).sum()),
        "at_local_cap": int((degree == local_cap).sum()),
        "global_fill": edges / global_cap if global_cap else 0.0,
        "local_capacity_fill": edges / local_max if local_max else 0.0,
        "rejected_local": rejected_local,
    }

def main():
    n = 60
    local_caps = [2, 4, 6, 8]
    global_ratios = [0.25, 0.50, 0.75, 1.00, 1.25]
    rows = []
    for cap in local_caps:
        local_max = n * cap // 2
        for ratio in global_ratios:
            global_cap = max(1, int(local_max * ratio))
            for seed in range(30):
                rows.append(run_condition(n, cap, global_cap, seed))
    results = pd.DataFrame(rows)
    summary = results.groupby(["local_cap", "global_cap"]).agg(
        runs=("seed", "count"), edges=("edges", "mean"),
        degree_sd=("degree_sd", "mean"), degree_gini=("degree_gini", "mean"),
        max_degree=("max_degree", "mean"), isolated=("isolated", "mean"),
        at_local_cap=("at_local_cap", "mean"),
        global_fill=("global_fill", "mean"),
        local_capacity_fill=("local_capacity_fill", "mean"),
        rejected_local=("rejected_local", "mean"),
    ).reset_index()
    print(summary.to_string(index=False, float_format=lambda x: f"{x:.4f}"))

if __name__ == "__main__":
    main()

import numpy as np
import pandas as pd
from scipy import stats

N, P, K, F, DT, STEPS = 24, 0.26, 0.45, 0.06, 0.04, 450
SEEDS = range(15000, 15030)
NOISE_SD = 0.22
ERASURE_LEVELS = (0, 0.25, 0.50, 0.75, 1.0)

def derivative(theta, time, adjacency, omega):
    degree = np.maximum(adjacency.sum(axis=1), 1)
    coupling = K * (np.sin(theta[None, :] - theta[:, None]) * adjacency).sum(axis=1) / degree
    return omega + coupling + F * np.sin(time - theta)

def rk4(theta, time, adjacency, omega):
    k1 = derivative(theta, time, adjacency, omega)
    k2 = derivative(theta + DT*k1/2, time + DT/2, adjacency, omega)
    k3 = derivative(theta + DT*k2/2, time + DT/2, adjacency, omega)
    k4 = derivative(theta + DT*k3, time + DT, adjacency, omega)
    return theta + DT*(k1 + 2*k2 + 2*k3 + k4)/6

def run(theta, adjacency, omega, time, steps, collect_interactions=False):
    interaction = np.zeros((N, N))
    activity = np.zeros((N, N))
    for step in range(steps):
        theta = rk4(theta, time + step*DT, adjacency, omega)
        if step >= steps - 250:
            activity += np.cos(theta[:, None] - theta[None, :])
            if collect_interactions:
                interaction += np.abs(np.sin(theta[:, None] - theta[None, :])) * adjacency
    return theta, time + steps*DT, activity/250, interaction/250

def order(theta):
    return abs(np.mean(np.exp(1j*theta)))

def state_similarity(a, b):
    return abs(np.mean(np.exp(1j*(a-b))))

def main():
    rows = []
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        upper = np.triu((rng.random((N, N)) < P).astype(int), 1)
        original = upper + upper.T
        omega = rng.normal(1.0, 0.2, N)
        theta = rng.uniform(-np.pi, np.pi, N)
        theta, time, _, interaction_trace = run(theta, original, omega, 0.0, STEPS, True)
        pairs = np.array(np.triu_indices(N, 1)).T
        original_edges = [(i, j) for i, j in pairs if original[i, j]]
        remove_count = max(1, int(round(0.40 * len(original_edges))))
        removed = rng.choice(len(original_edges), remove_count, replace=False)
        damaged = original.copy()
        for index in removed:
            i, j = original_edges[index]
            damaged[i, j] = damaged[j, i] = 0
        target_edges = int(original.sum() // 2)
        damaged_edges = int(damaged.sum() // 2)
        theta_d, time_d, damaged_activity, _ = run(theta.copy(), damaged, omega, time, STEPS)
        candidates = [(i, j) for i, j in pairs if damaged[i, j] == 0]

        def recover(scores):
            result = damaged.copy()
            needed = target_edges - damaged_edges
            ranked = sorted(candidates, key=lambda pair: scores[pair[0], pair[1]], reverse=True)
            for i, j in ranked[:needed]:
                result[i, j] = result[j, i] = 1
            return result

        methods = {"activity_only": recover(damaged_activity)}
        for dose in ERASURE_LEVELS:
            local_i = np.full((N, N), np.nan)
            local_j = np.full((N, N), np.nan)
            for i, j in candidates:
                obs_i = interaction_trace[i, j] + rng.normal(0, NOISE_SD)
                obs_j = interaction_trace[i, j] + rng.normal(0, NOISE_SD)
                if rng.random() >= dose: local_i[i, j] = obs_i
                if rng.random() >= dose: local_j[i, j] = obs_j
            scores = np.zeros((N, N))
            for i, j in candidates:
                available = [v for v in (local_i[i, j], local_j[i, j]) if np.isfinite(v)]
                scores[i, j] = np.mean(available) if available else damaged_activity[i, j]
            methods[f"distributed_erase_{int(dose*100)}"] = recover(scores)

        for method, adjacency in methods.items():
            theta_r, _, _, _ = run(theta_d.copy(), adjacency, omega, time_d, STEPS)
            overlap = sum(adjacency[i, j] for i, j in original_edges) / len(original_edges)
            rows.append({"seed":seed, "method":method, "R":order(theta_r),
                         "edge_overlap":overlap, "state_similarity":state_similarity(theta_r, theta),
                         "edges":int(adjacency.sum()//2)})

    results = pd.DataFrame(rows)
    results.to_csv("omega_info_09_results.csv", index=False)
    results.groupby("method")[["R","edge_overlap","state_similarity"]].agg(["mean","std"]).to_csv("omega_info_09_summary.csv")
    wide = results.pivot(index="seed", columns="method", values="edge_overlap")
    comparisons = []
    for method in [f"distributed_erase_{x}" for x in (0,25,50,75,100)]:
        delta = wide[method] - wide["activity_only"]
        if np.allclose(delta, 0):
            mean, low, high, p_value = 0.0, 0.0, 0.0, 1.0
        else:
            mean = float(delta.mean())
            low, high = stats.t.interval(0.95, len(delta)-1, loc=mean, scale=stats.sem(delta))
            p_value = float(stats.ttest_rel(wide[method], wide["activity_only"]).pvalue)
        comparisons.append({"comparison":f"{method} - activity_only","metric":"edge_overlap",
                            "delta_mean":mean,"ci95_low":low,"ci95_high":high,
                            "p_value":p_value,"n":len(delta)})
    pd.DataFrame(comparisons).to_csv("omega_info_09_comparisons.csv", index=False)

if __name__ == "__main__":
    main()

"""Ω-INFO-08: explicit historical-trace recovery vs activity-only recovery.
Python 3; dependencies: numpy, pandas, scipy.
Run: python omega_info_08.py
Writes raw results, condition summary, and paired comparisons as CSV files.
"""
import numpy as np
import pandas as pd
from math import pi
from scipy.stats import sem, t as student_t, ttest_rel

N, P, K, F, DT = 24, 0.26, 0.45, 0.06, 0.04
DYNAMIC_STEPS, LEARNING_STEPS, REPEATS = 450, 450, 30
MEMORY_WEIGHT = 0.75

def make_graph(rng):
    upper = np.triu((rng.random((N, N)) < P).astype(float), 1)
    return upper + upper.T

def edges_of(a):
    return [(i, j) for i in range(N) for j in range(i + 1, N) if a[i, j] > 0]

def simulate(theta, adjacency, omega, start_time, steps, learn=False):
    degree = np.maximum(adjacency.sum(axis=1), 1.0)
    evidence = np.zeros((N, N))
    count, recent = 0, []

    def derivative(state, time):
        diff = state[None, :] - state[:, None]
        coupling = K * (adjacency * np.sin(diff)).sum(axis=1) / degree
        forcing = F * np.sin(time - state)
        return omega + coupling + forcing

    for step in range(steps):
        time = start_time + step * DT
        k1 = derivative(theta, time)
        k2 = derivative(theta + DT*k1/2, time + DT/2)
        k3 = derivative(theta + DT*k2/2, time + DT/2)
        k4 = derivative(theta + DT*k3, time + DT)
        theta = theta + DT*(k1 + 2*k2 + 2*k3 + k4)/6
        if learn and step >= steps - 250:
            evidence += np.cos(theta[:, None] - theta[None, :])
            count += 1
        elif not learn and step >= steps - 100:
            recent.append(abs(np.mean(np.exp(1j * theta))))

    if learn:
        return theta, evidence / count
    return theta, float(np.mean(recent))

def recover(damaged, activity, target_edges, memory=None):
    result = damaged.copy()
    missing = target_edges - int(result.sum() / 2)
    candidates = [(i, j) for i in range(N) for j in range(i+1, N)
                  if result[i, j] == 0]
    scores = [
        activity[i, j] + (MEMORY_WEIGHT * memory[i, j] if memory is not None else 0.0)
        for i, j in candidates
    ]
    for index in np.argsort(scores)[::-1][:missing]:
        i, j = candidates[index]
        result[i, j] = result[j, i] = 1.0
    return result

def random_recovery(damaged, rng, target_edges):
    result = damaged.copy()
    candidates = [(i, j) for i in range(N) for j in range(i+1, N)
                  if result[i, j] == 0]
    missing = target_edges - int(result.sum() / 2)
    for index in rng.choice(len(candidates), missing, replace=False):
        i, j = candidates[index]
        result[i, j] = result[j, i] = 1.0
    return result

def edge_overlap(original, recovered):
    upper_a, upper_b = np.triu(original, 1), np.triu(recovered, 1)
    return float((upper_a * upper_b).sum() / upper_a.sum())

def main():
    rows = []
    for seed in range(REPEATS):
        rng = np.random.default_rng(15000 + seed)
        original = make_graph(rng)
        target_edges = int(original.sum() / 2)
        omega = rng.normal(1.0, 0.20, N)
        theta = rng.uniform(-pi, pi, N)

        baseline_state, _ = simulate(theta.copy(), original, omega, 0, DYNAMIC_STEPS)
        damaged = original.copy()
        original_edges = edges_of(original)
        removed_count = int(round(0.40 * len(original_edges)))
        for index in rng.choice(len(original_edges), removed_count, replace=False):
            i, j = original_edges[index]
            damaged[i, j] = damaged[j, i] = 0.0

        damaged_state, _ = simulate(
            baseline_state.copy(), damaged, omega, DYNAMIC_STEPS*DT, DYNAMIC_STEPS
        )
        learning_state, activity = simulate(
            damaged_state.copy(), damaged, omega, 2*DYNAMIC_STEPS*DT,
            LEARNING_STEPS, learn=True
        )

        # Explicit history trace stores the pre-damage edge identities.
        history = np.zeros((N, N))
        for i, j in original_edges:
            history[i, j] = history[j, i] = 1.0

        # Negative control: same number of remembered pairs, randomized identities.
        all_pairs = [(i, j) for i in range(N) for j in range(i+1, N)]
        shuffled_history = np.zeros((N, N))
        for index in rng.choice(len(all_pairs), len(original_edges), replace=False):
            i, j = all_pairs[index]
            shuffled_history[i, j] = shuffled_history[j, i] = 1.0

        conditions = {
            "local_activity": recover(damaged, activity, target_edges),
            "historical_trace": recover(damaged, activity, target_edges, history),
            "shuffled_trace_control": recover(damaged, activity, target_edges, shuffled_history),
            "random_recovery": random_recovery(damaged, rng, target_edges),
            "oracle_exact_restore": original.copy(),
        }

        for name, graph in conditions.items():
            final_state, order = simulate(
                learning_state.copy(), graph, omega, 3*DYNAMIC_STEPS*DT, DYNAMIC_STEPS
            )
            state_similarity = abs(np.mean(np.exp(
                1j * ((final_state-final_state.mean()) -
                      (baseline_state-baseline_state.mean()))
            )))
            rows.append({
                "seed": seed, "condition": name,
                "edges": int(graph.sum()/2), "R": order,
                "edge_overlap_original": edge_overlap(original, graph),
                "state_similarity": float(state_similarity),
            })

    raw = pd.DataFrame(rows)
    raw.to_csv("omega_info_08_results.csv", index=False)
    summary = raw.groupby("condition").agg(
        R_mean=("R", "mean"), R_sem=("R", sem),
        overlap_mean=("edge_overlap_original", "mean"),
        overlap_sem=("edge_overlap_original", sem),
        state_similarity_mean=("state_similarity", "mean"),
        state_similarity_sem=("state_similarity", sem),
        edges_mean=("edges", "mean"),
    ).reset_index()
    summary.to_csv("omega_info_08_summary.csv", index=False)

    wide_overlap = raw.pivot(index="seed", columns="condition", values="edge_overlap_original")
    wide_r = raw.pivot(index="seed", columns="condition", values="R")
    comparisons = []
    pairs = [
        ("historical_trace", "local_activity"),
        ("historical_trace", "shuffled_trace_control"),
        ("historical_trace", "random_recovery"),
        ("local_activity", "random_recovery"),
    ]
    for left, right in pairs:
        delta = wide_overlap[left] - wide_overlap[right]
        ci = student_t.ppf(0.975, len(delta)-1) * sem(delta)
        r_delta = wide_r[left] - wide_r[right]
        comparisons.append({
            "comparison": f"{left} - {right}",
            "delta_overlap": delta.mean(),
            "ci_low": delta.mean()-ci, "ci_high": delta.mean()+ci,
            "p_overlap_paired_t": ttest_rel(wide_overlap[left], wide_overlap[right]).pvalue,
            "delta_R": r_delta.mean(),
            "p_R_paired_t": ttest_rel(wide_r[left], wide_r[right]).pvalue,
        })
    pd.DataFrame(comparisons).to_csv("omega_info_08_comparisons.csv", index=False)
    print(summary.to_string(index=False))
    print(pd.DataFrame(comparisons).to_string(index=False))

if __name__ == "__main__":
    main()

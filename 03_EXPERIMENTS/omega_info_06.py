"""Ω-INFO-06: topology, recovery and phase-state similarity.
Python 3; dependencies: numpy, pandas, scipy.
The external drive phase uses continuous global time across all segments.
"""
import numpy as np
import pandas as pd
from math import pi

N, P, K, F, DT, STEPS = 24, 0.26, 0.45, 0.06, 0.04, 500
SEEDS = range(24)

def make_graph(rng):
    upper = np.triu((rng.random((N, N)) < P).astype(float), 1)
    return upper + upper.T

def run(theta, adjacency, omega, t0):
    degree = np.maximum(adjacency.sum(axis=1), 1.0)
    recent = []
    def derivative(th, time):
        phase_diff = th[None, :] - th[:, None]
        coupling = K * (adjacency * np.sin(phase_diff)).sum(axis=1) / degree
        return omega + coupling + F * np.sin(time - th)
    for step in range(STEPS):
        time = t0 + step * DT
        k1 = derivative(theta, time)
        k2 = derivative(theta + DT*k1/2, time + DT/2)
        k3 = derivative(theta + DT*k2/2, time + DT/2)
        k4 = derivative(theta + DT*k3, time + DT)
        theta = theta + DT*(k1 + 2*k2 + 2*k3 + k4)/6
        if step >= STEPS - 100:
            recent.append(abs(np.mean(np.exp(1j * theta))))
    return theta, float(np.mean(recent))

def random_damage(adjacency, rng, fraction=0.40):
    damaged = adjacency.copy()
    edges = np.array(np.where(np.triu(damaged, 1))).T
    count = round(len(edges) * fraction)
    for idx in rng.choice(len(edges), count, replace=False):
        i, j = edges[idx]
        damaged[i, j] = damaged[j, i] = 0.0
    return damaged

def targeted_damage(adjacency, fraction=0.40):
    damaged = adjacency.copy()
    count = round(adjacency.sum()/2 * fraction)
    for _ in range(count):
        edges = np.array(np.where(np.triu(damaged, 1))).T
        degree = damaged.sum(axis=1)
        scores = degree[edges[:, 0]] + degree[edges[:, 1]]
        i, j = edges[np.argmax(scores)]
        damaged[i, j] = damaged[j, i] = 0.0
    return damaged

def random_rewire_same_edge_count(adjacency, rng):
    pairs = [(i, j) for i in range(N) for j in range(i+1, N)]
    count = int(adjacency.sum()/2)
    rewired = np.zeros_like(adjacency)
    for idx in rng.choice(len(pairs), count, replace=False):
        i, j = pairs[idx]
        rewired[i, j] = rewired[j, i] = 1.0
    return rewired

def phase_state_similarity(x, y):
    # Compare phase configurations after removing their common/global phase.
    dx, dy = x - x.mean(), y - y.mean()
    return float(abs(np.mean(np.exp(1j * (dx - dy)))))

def main():
    rows = []
    for seed in SEEDS:
        rng = np.random.default_rng(9000 + seed)
        adjacency = make_graph(rng)
        omega = rng.normal(1.0, 0.20, N)
        initial = rng.uniform(-pi, pi, N)

        baseline_state, r_baseline = run(initial.copy(), adjacency, omega, 0.0)
        counterfactual_state, r_counterfactual = run(
            baseline_state.copy(), adjacency, omega, STEPS*DT
        )

        random_damaged = random_damage(adjacency, rng)
        damaged_state, r_damaged = run(
            baseline_state.copy(), random_damaged, omega, STEPS*DT
        )

        original_state, r_original = run(
            damaged_state.copy(), adjacency, omega, 2*STEPS*DT
        )
        rewired = random_rewire_same_edge_count(adjacency, rng)
        rewired_state, r_rewired = run(
            damaged_state.copy(), rewired, omega, 2*STEPS*DT
        )
        no_edges = np.zeros_like(adjacency)
        no_edge_state, r_no_edges = run(
            damaged_state.copy(), no_edges, omega, 2*STEPS*DT
        )

        targeted = targeted_damage(adjacency)
        targeted_state, r_targeted = run(
            baseline_state.copy(), targeted, omega, STEPS*DT
        )
        targeted_recovery_state, r_targeted_recovery = run(
            targeted_state.copy(), adjacency, omega, 2*STEPS*DT
        )

        rows.append({
            "seed": seed,
            "edges": int(adjacency.sum()/2),
            "R_baseline": r_baseline,
            "R_undamaged_continuation": r_counterfactual,
            "R_random_damage": r_damaged,
            "R_recover_original": r_original,
            "R_recover_rewired_equal_edges": r_rewired,
            "R_no_coupling": r_no_edges,
            "R_targeted_damage": r_targeted,
            "R_targeted_recovery": r_targeted_recovery,
            "state_sim_original": phase_state_similarity(original_state, counterfactual_state),
            "state_sim_rewired": phase_state_similarity(rewired_state, counterfactual_state),
            "state_sim_no_coupling": phase_state_similarity(no_edge_state, counterfactual_state),
            "state_sim_targeted_recovery": phase_state_similarity(targeted_recovery_state, counterfactual_state),
        })

    pd.DataFrame(rows).to_csv("omega_info_06_results.csv", index=False)
    print(pd.DataFrame(rows).to_string(index=False))

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Ω-INFO-10: movable, context-sensitive memory pilot.

This is an engineered-memory experiment, not a test of emergent memory.
Run: python omega_info_10.py
Outputs: omega_info_10_results.csv and omega_info_10_summary.csv
"""
import numpy as np
import pandas as pd

N = 24
M = 48
PAIRS = np.array([(i, j) for i in range(N) for j in range(i + 1, N)], dtype=int)
P = len(PAIRS)
SEEDS = range(15000, 15060)
DECAY = 0.12
PHASES = (("A1", "A"), ("B", "B"), ("A2", "A"))


def make_graph(rng, avoid=None):
    order = rng.permutation(P)
    if avoid is None:
        chosen = order[:M].tolist()
    else:
        avoid_set = set(avoid)
        candidates = [k for k in order if k not in avoid_set]
        chosen = candidates[:M]
        if len(chosen) < M:
            chosen += [k for k in order if k in avoid_set][:M-len(chosen)]
    return np.array(sorted(chosen), dtype=int)


def overlap(scores, target):
    predicted = np.argpartition(scores, -M)[-M:]
    return len(set(predicted).intersection(set(target))) / M


def run_phase(rng, target, prior, steps=160, batch=16, learning_rate=0.11):
    weights = 0.55 * (prior - 0.5) * 2.0
    target_set = set(target.tolist())
    negatives = np.array([k for k in range(P) if k not in target_set], dtype=int)
    history = []
    for step in range(1, steps + 1):
        positives = rng.choice(target, size=batch // 2, replace=True)
        sampled_negatives = rng.choice(negatives, size=batch // 2, replace=True)
        weights[positives] += learning_rate * (1.0 - 1.0 / (1.0 + np.exp(-weights[positives])))
        weights[sampled_negatives] -= learning_rate * (1.0 / (1.0 + np.exp(-weights[sampled_negatives])))
        if step % 4 == 0:
            history.append((step, overlap(weights, target)))
    return weights, history


def to_memory(weights):
    z = (weights - weights.mean()) / (weights.std() + 1e-8)
    return 1.0 / (1.0 + np.exp(-z))


def first_stable_hit(history, threshold=0.70, consecutive=3):
    values = [value for _, value in history]
    for index in range(len(values) - consecutive + 1):
        if all(value >= threshold for value in values[index:index + consecutive]):
            return history[index][0]
    return np.nan


def run_seed(seed):
    graph_rng = np.random.default_rng(seed)
    graph_a = make_graph(graph_rng)
    graph_b = make_graph(graph_rng, avoid=graph_a)
    records = []

    for method in ("no_memory", "static_global", "dynamic_context", "shuffled_context", "oracle"):
        # Common random numbers: identical stochastic observation streams per method.
        rng = np.random.default_rng(seed + 100000)
        memory_a = np.full(P, 0.5)
        memory_b = np.full(P, 0.5)
        global_memory = np.full(P, 0.5)

        for phase_name, context in PHASES:
            target = graph_a if context == "A" else graph_b
            if method == "no_memory":
                prior = np.full(P, 0.5)
            elif method == "static_global":
                prior = global_memory.copy()
            elif method == "dynamic_context":
                prior = (memory_a if context == "A" else memory_b).copy()
            elif method == "shuffled_context":
                prior = (memory_b if context == "A" else memory_a).copy()
            else:
                prior = np.full(P, 0.5)
                prior[target] = 0.99

            weights, history = run_phase(rng, target, prior)
            records.append({
                "seed": seed,
                "method": method,
                "phase": phase_name,
                "context": context,
                "steps_to_criterion": first_stable_hit(history),
                "final_overlap": history[-1][1],
            })
            learned_trace = to_memory(weights)

            if method == "static_global":
                global_memory = (1.0 - DECAY) * global_memory + DECAY * learned_trace
            elif method in ("dynamic_context", "shuffled_context"):
                if context == "A":
                    memory_b *= (1.0 - DECAY)  # inactive context trace decays
                    memory_a = (1.0 - DECAY) * memory_a + DECAY * learned_trace
                else:
                    memory_a *= (1.0 - DECAY)  # inactive context trace decays
                    memory_b = (1.0 - DECAY) * memory_b + DECAY * learned_trace
    return records


def main():
    frame = pd.DataFrame([row for seed in SEEDS for row in run_seed(seed)])
    frame.to_csv("omega_info_10_results.csv", index=False)
    summary = (frame.groupby(["method", "phase"], as_index=False)
               .agg(mean_steps=("steps_to_criterion", "mean"),
                    sd_steps=("steps_to_criterion", "std"),
                    mean_final_overlap=("final_overlap", "mean"),
                    n=("seed", "count")))
    summary.to_csv("omega_info_10_summary.csv", index=False)
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Ω-INFO-10B: context-cue reliability and temporal decay pilot."""
import math
import numpy as np
import pandas as pd

N, M = 24, 48
P = N * (N - 1) // 2
SEEDS = range(17000, 17060)
B_DURATIONS = (40, 160, 640)
CUE_ERRORS = (0.0, 0.10, 0.25, 0.50)
METHODS = ("no_memory", "static_global", "dynamic_context", "shuffled_context")


def make_graph(rng, avoid=None):
    order = rng.permutation(P)
    if avoid is None:
        chosen = order[:M].tolist()
    else:
        avoid_set = set(avoid)
        candidates = [x for x in order if x not in avoid_set]
        chosen = candidates[:M]
        if len(chosen) < M:
            chosen += [x for x in order if x in avoid_set][:M-len(chosen)]
    return np.array(sorted(chosen), dtype=int)


def overlap(scores, target):
    predicted = np.argpartition(scores, -M)[-M:]
    return len(set(predicted).intersection(set(target))) / M


def learn_phase(rng, target, prior, steps, learning_rate=0.11, batch=16):
    weights = 0.55 * (prior - 0.5) * 2.0
    target_set = set(target.tolist())
    negatives = np.array([k for k in range(P) if k not in target_set], dtype=int)
    history = []
    for step in range(4, steps + 1, 4):
        positives = rng.choice(target, size=(4, batch // 2), replace=True).ravel()
        sampled_negatives = rng.choice(negatives, size=(4, batch // 2), replace=True).ravel()
        positive_counts = np.bincount(positives, minlength=P)
        negative_counts = np.bincount(sampled_negatives, minlength=P)
        sigmoid = 1.0 / (1.0 + np.exp(-weights))
        weights += learning_rate * (
            positive_counts * (1.0 - sigmoid) - negative_counts * sigmoid
        )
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
    for duration in B_DURATIONS:
        for cue_error in CUE_ERRORS:
            cue_rng = np.random.default_rng(
                seed + int(duration * 13) + int(cue_error * 10000) + 500000
            )
            cue_wrong = bool(cue_rng.random() < cue_error)
            for method in METHODS:
                rng = np.random.default_rng(
                    seed + 900000 + int(duration * 13) + int(cue_error * 10000)
                )
                memory_a = np.full(P, 0.5)
                memory_b = np.full(P, 0.5)
                global_memory = np.full(P, 0.5)

                weights_a1, _ = learn_phase(rng, graph_a, np.full(P, 0.5), 160)
                trace_a = to_memory(weights_a1)
                if method in ("dynamic_context", "shuffled_context"):
                    memory_a = 0.88 * memory_a + 0.12 * trace_a
                elif method == "static_global":
                    global_memory = 0.88 * global_memory + 0.12 * trace_a

                if method == "no_memory":
                    prior_b = np.full(P, 0.5)
                elif method == "static_global":
                    prior_b = global_memory.copy()
                elif method == "dynamic_context":
                    prior_b = memory_b.copy()
                else:
                    prior_b = memory_a.copy()

                weights_b, history_b = learn_phase(rng, graph_b, prior_b, duration)
                trace_b = to_memory(weights_b)
                if method == "static_global":
                    global_memory = 0.88 * global_memory + 0.12 * trace_b
                elif method in ("dynamic_context", "shuffled_context"):
                    memory_a *= math.exp(-0.001 * duration)
                    memory_b = 0.88 * memory_b + 0.12 * trace_b

                if method == "no_memory":
                    prior_a2 = np.full(P, 0.5)
                elif method == "static_global":
                    prior_a2 = global_memory.copy()
                elif method == "dynamic_context":
                    prior_a2 = (memory_b if cue_wrong else memory_a).copy()
                else:
                    prior_a2 = (memory_a if cue_wrong else memory_b).copy()

                _, history_a2 = learn_phase(rng, graph_a, prior_a2, 160)
                records.append({
                    "seed": seed,
                    "B_duration": duration,
                    "cue_error": cue_error,
                    "cue_wrong": int(cue_wrong),
                    "method": method,
                    "B_steps_to_criterion": first_stable_hit(history_b),
                    "A2_steps_to_criterion": first_stable_hit(history_a2),
                    "A2_final_overlap": history_a2[-1][1],
                })
    return records


def main():
    frame = pd.DataFrame([row for seed in SEEDS for row in run_seed(seed)])
    frame.to_csv("omega_info_10b_results.csv", index=False)
    summary = (frame.groupby(["B_duration", "cue_error", "method"], as_index=False)
               .agg(mean_A2_steps=("A2_steps_to_criterion", "mean"),
                    sd_A2_steps=("A2_steps_to_criterion", "std"),
                    mean_B_steps=("B_steps_to_criterion", "mean"),
                    mean_A2_final_overlap=("A2_final_overlap", "mean"),
                    n=("seed", "count")))
    summary.to_csv("omega_info_10b_summary.csv", index=False)
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()

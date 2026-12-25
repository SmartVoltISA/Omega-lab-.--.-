#!/usr/bin/env python3
"""Ω-INFO-13: separate state memory and trajectory memory.

Synthetic online prediction task. Context labels are used only for evaluation
and for the oracle upper-bound condition; ordinary methods do not receive them.
The task tests whether previous-state/response transitions help retrieve
context-appropriate responses, and how noise affects memory fragmentation.

Run: python omega_info_13.py
Requires numpy, pandas, scipy.
Writes seed_results, summary and paired_comparisons CSV files.
"""
import numpy as np
import pandas as pd
from scipy import stats

CONTEXTS = {
    "A":  (np.array([-2.0, 0.0]), np.array([-1.5, -1.0])),
    "B":  (np.array([ 2.0, 0.0]), np.array([ 1.5,  1.0])),
    "C1": (np.array([ 0.0, 2.0]), np.array([-2.0,  1.0])),
    "C2": (np.array([ 0.0, 2.0]), np.array([ 2.0, -1.0])),
}
SEQUENCE = ["A", "B", "A", "C1", "C2", "C1", "A"]
NOISE_LEVELS = (0.25, 0.60, 1.00)
SEEDS = range(3000, 3060)
BLOCK_SIZE = 24
NOVELTY_THRESHOLD = 1.65
OUTPUT_LEARNING_RATE = 0.18
METHODS = ("no_memory", "state_only", "trajectory_only",
           "combined", "shuffled_transition", "oracle")

def make_stream(seed, noise):
    rng = np.random.default_rng(seed + int(noise * 10000))
    xs, ys, labels = [], [], []
    for label in SEQUENCE:
        cue_center, response_center = CONTEXTS[label]
        for _ in range(BLOCK_SIZE):
            x = cue_center + rng.normal(0, noise, 2)
            y = response_center + 0.25 * (x - cue_center) + rng.normal(0, noise, 2)
            xs.append(x); ys.append(y); labels.append(label)
    xs, ys = np.asarray(xs), np.asarray(ys)
    previous_x = np.vstack([np.zeros(2), xs[:-1]])
    previous_y = np.vstack([np.zeros(2), ys[:-1]])
    return xs, ys, np.asarray(labels), previous_x, previous_y

def run_method(seed, noise, method):
    x, y, labels, px, py = make_stream(seed, noise)
    rng = np.random.default_rng(seed + 900000 + int(noise * 1000))
    if method == "shuffled_transition":
        py = py[rng.permutation(len(py))]
        px = px[rng.permutation(len(px))]

    centers, outputs, counts = [], [], []
    global_mean, global_n = np.zeros(2), 0
    oracle = {}
    losses, hits = [], []

    for i, (xi, yi, label) in enumerate(zip(x, y, labels)):
        if method == "no_memory":
            prediction = global_mean.copy() if global_n else np.zeros(2)
        elif method == "oracle":
            prediction = oracle[label][0].copy() if label in oracle else (
                global_mean.copy() if global_n else np.zeros(2))
        else:
            if method == "state_only":
                feature = xi
            elif method == "trajectory_only":
                feature = np.r_[px[i], py[i]]
            else:
                feature = np.r_[xi, px[i], py[i]]
            if centers:
                distances = np.linalg.norm(np.asarray(centers) - feature, axis=1)
                cluster = int(distances.argmin())
                if distances[cluster] > NOVELTY_THRESHOLD:
                    cluster = None
            else:
                cluster = None
            prediction = (global_mean.copy() if global_n else np.zeros(2)) if cluster is None else outputs[cluster].copy()

        error = float(np.mean((prediction - yi) ** 2))
        losses.append(error)
        hits.append(int(error < 0.20))

        global_n += 1
        global_mean += (yi - global_mean) / global_n

        if method == "oracle":
            if label in oracle:
                mean, n = oracle[label]
                oracle[label] = [mean + (yi - mean) / (n + 1), n + 1]
            else:
                oracle[label] = [yi.copy(), 1]
        elif method != "no_memory":
            if method == "state_only":
                feature = xi
            elif method == "trajectory_only":
                feature = np.r_[px[i], py[i]]
            else:
                feature = np.r_[xi, px[i], py[i]]
            if centers:
                distances = np.linalg.norm(np.asarray(centers) - feature, axis=1)
                cluster = int(distances.argmin())
                if distances[cluster] > NOVELTY_THRESHOLD:
                    cluster = None
            else:
                cluster = None
            if cluster is None:
                centers.append(feature.copy())
                outputs.append(yi.copy())
                counts.append(1)
            else:
                counts[cluster] += 1
                centers[cluster] += (feature - centers[cluster]) / counts[cluster]
                outputs[cluster] += OUTPUT_LEARNING_RATE * (yi - outputs[cluster])

    return float(np.mean(losses)), float(np.mean(hits)), (
        len(centers) if method not in ("no_memory", "oracle") else np.nan)

def paired_comparisons(frame):
    rows = []
    for noise in NOISE_LEVELS:
        pivot = frame[frame.noise_sd == noise].pivot(
            index="seed", columns="method", values="mse")
        for method in ("state_only", "trajectory_only", "combined",
                       "shuffled_transition", "oracle"):
            difference = pivot.no_memory - pivot[method]
            ci = stats.t.interval(0.95, len(difference)-1,
                loc=difference.mean(), scale=stats.sem(difference))
            _, p = stats.ttest_rel(pivot.no_memory, pivot[method])
            rows.append({
                "noise_sd": noise, "metric": "MSE_reduction_vs_no_memory",
                "method": method, "mean_improvement": difference.mean(),
                "ci95_low": ci[0], "ci95_high": ci[1],
                "p_value": p, "n": len(difference)
            })
    return pd.DataFrame(rows)

def main():
    rows = []
    for noise in NOISE_LEVELS:
        for seed in SEEDS:
            for method in METHODS:
                mse, hit_rate, clusters = run_method(seed, noise, method)
                rows.append({
                    "seed": seed, "noise_sd": noise, "method": method,
                    "mse": mse, "hit_rate": hit_rate, "clusters": clusters
                })
    frame = pd.DataFrame(rows)
    summary = frame.groupby(["noise_sd", "method"], as_index=False).agg(
        mean_mse=("mse", "mean"), sd_mse=("mse", "std"),
        mean_hit_rate=("hit_rate", "mean"),
        mean_clusters=("clusters", "mean"),
        sd_clusters=("clusters", "std"), n=("seed", "count"))
    comparisons = paired_comparisons(frame)
    frame.to_csv("omega_info_13_seed_results.csv", index=False)
    summary.to_csv("omega_info_13_summary.csv", index=False)
    comparisons.to_csv("omega_info_13_paired_comparisons.csv", index=False)
    print(summary.to_string(index=False))
    print(comparisons.to_string(index=False))

if __name__ == "__main__":
    main()

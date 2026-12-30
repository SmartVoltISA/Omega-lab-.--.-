#!/usr/bin/env python3
"""Ω-Education Experiment 009: controlled model revision after feedback.

Synthetic experiment only. NumPy and pandas required.
"""
import numpy as np
import pandas as pd
from pathlib import Path

OUT = Path(__file__).resolve().parent

def generate(n, threshold, rng, noise=0.03, random_labels=False):
    latent = rng.binomial(1, 0.5, size=(n, 12))
    scales = rng.uniform(0.75, 1.25, 12)
    offsets = rng.uniform(-0.2, 0.2, 12)
    observed = latent * scales + offsets + rng.normal(0, 0.22, (n, 12))
    normalized = (observed - offsets) / scales
    score = normalized.mean(axis=1)
    labels = (latent.mean(axis=1) >= threshold).astype(int)
    if noise:
        flip = rng.random(n) < noise
        labels = np.where(flip, 1 - labels, labels)
    if random_labels:
        labels = rng.integers(0, 2, n)
    return score, labels

def choose_threshold(scores, labels):
    candidates = np.linspace(0.15, 0.85, 141)
    acc = [np.mean((scores >= t) == labels) for t in candidates]
    return float(candidates[int(np.argmax(acc))])

def balanced_accuracy(pred, truth):
    pos = truth == 1
    neg = truth == 0
    if not pos.any() or not neg.any():
        return float("nan")
    return float((np.mean(pred[pos] == 1) + np.mean(pred[neg] == 0)) / 2)

def run():
    conditions = [
        ("shared_rule", 0.60, False),
        ("changed_low", 0.35, False),
        ("changed_high", 0.80, False),
        ("random_labels", 0.60, True),
    ]
    rows = []
    for condition, target_rule, random_labels in conditions:
        for seed in range(100):
            offset = {"shared_rule": 0, "changed_low": 1000,
                      "changed_high": 2000, "random_labels": 3000}[condition]
            rng = np.random.default_rng(10000 + seed + offset)
            src_score, src_y = generate(400, 0.60, rng)
            target_score, target_y = generate(580, target_rule, rng,
                                              random_labels=random_labels)
            audit_score, audit_y = target_score[:80], target_y[:80]
            test_score, test_y = target_score[80:], target_y[80:]

            old_threshold = choose_threshold(src_score, src_y)
            proposed = choose_threshold(audit_score[:40], audit_y[:40])
            old_validation = np.mean((audit_score[40:] >= old_threshold) == audit_y[40:])
            new_validation = np.mean((audit_score[40:] >= proposed) == audit_y[40:])
            accepted = bool(new_validation >= old_validation + 0.10)
            revised_threshold = proposed if accepted else old_threshold
            naive_threshold = choose_threshold(audit_score, audit_y)

            for method, threshold in [
                ("static", old_threshold),
                ("naive_update", naive_threshold),
                ("controlled_revision", revised_threshold),
            ]:
                pred = test_score >= threshold
                pos, neg = test_y == 1, test_y == 0
                bal = (np.mean(pred[pos] == 1) + np.mean(pred[neg] == 0)) / 2
                rows.append({
                    "condition": condition, "seed": seed, "method": method,
                    "source_threshold": old_threshold,
                    "proposed_threshold": proposed,
                    "applied_threshold": threshold,
                    "validation_old_accuracy": np.mean((audit_score[40:] >= old_threshold) == audit_y[40:]),
                    "validation_proposed_accuracy": np.mean((audit_score[40:] >= proposed) == audit_y[40:]),
                    "revision_accepted": accepted,
                    "test_accuracy": float(np.mean(pred == test_y)),
                    "test_balanced_accuracy": float(bal),
                    "target_rule": target_rule,
                    "random_labels": random_labels,
                    "audit_total": 80, "revision_fit_n": 40, "validation_n": 40,
                    "test_n": 500,
                })
    raw = pd.DataFrame(rows)
    raw.to_csv(OUT / "raw_trials.csv", index=False)
    summary = raw.groupby(["condition", "method"]).agg(
        n=("seed", "count"),
        accuracy=("test_accuracy", "mean"),
        balanced_accuracy=("test_balanced_accuracy", "mean"),
        revision_accept_rate=("revision_accepted", "mean"),
        mean_applied_threshold=("applied_threshold", "mean"),
    ).reset_index()
    summary.to_csv(OUT / "summary.csv", index=False)
    return raw, summary

if __name__ == "__main__":
    raw, summary = run()
    print(summary.to_string(index=False))

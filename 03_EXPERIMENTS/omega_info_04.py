#!/usr/bin/env python3
"""Ω-INFO-04: collective response in a network of coupled phase oscillators.

This is an abstract dynamical-systems test, NOT an atomic or quantum model.
Run: python omega_info_04.py
Dependencies: numpy, pandas, scipy
"""
import numpy as np
import pandas as pd
from scipy.stats import sem

def run_trial(seed, n=24, coupling_strength=0.35, forcing=0.06,
              drive_frequency=1.0, steps=1800, burn=900, connected=True):
    rng = np.random.default_rng(seed)
    natural_frequency = rng.normal(1.0, 0.20, n)
    phase = rng.uniform(-np.pi, np.pi, n)

    upper = np.triu((rng.random((n, n)) < (6 / (n - 1))).astype(float), 1)
    adjacency = upper + upper.T
    if not connected:
        adjacency[:] = 0.0

    degree = adjacency.sum(axis=1)
    normalizer = np.maximum(degree, 1.0)
    dt = 0.08
    coherence, rotating_frame = [], []

    for step in range(steps):
        time = step * dt
        phase_difference = phase[None, :] - phase[:, None]
        interaction = (adjacency * np.sin(phase_difference)).sum(axis=1) / normalizer
        derivative = (natural_frequency
                      + coupling_strength * interaction
                      + forcing * np.sin(drive_frequency * time - phase))
        phase = (phase + dt * derivative + np.pi) % (2 * np.pi) - np.pi

        if step >= burn:
            order_parameter = np.exp(1j * phase).mean()
            coherence.append(abs(order_parameter))
            rotating_frame.append(order_parameter * np.exp(-1j * drive_frequency * time))

    return float(np.mean(coherence)), float(abs(np.mean(rotating_frame))), float(np.mean(degree))

def main():
    rows = []
    for strength in (0.0, 0.20, 0.45, 0.80):
        for condition in ("network", "no_coupling"):
            trials = np.array([
                run_trial(seed + 300, coupling_strength=strength,
                          connected=(condition == "network"))
                for seed in range(12)
            ])
            rows.append({
                "coupling_strength": strength,
                "condition": condition,
                "mean_order_parameter_R": trials[:, 0].mean(),
                "sem_order_parameter_R": sem(trials[:, 0]),
                "mean_drive_locked_component": trials[:, 1].mean(),
                "sem_drive_locked_component": sem(trials[:, 1]),
                "mean_degree": trials[:, 2].mean(),
                "replicates": len(trials),
            })
    result = pd.DataFrame(rows)
    print(result.to_string(index=False))
    result.to_csv("omega_info_04_results.csv", index=False)

if __name__ == "__main__":
    main()

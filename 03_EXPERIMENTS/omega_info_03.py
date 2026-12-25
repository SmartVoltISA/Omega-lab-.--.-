"""Ω-INFO-03: collective response of a coupled network to periodic probes.
Requires Python 3.10+, numpy, pandas.
This is a nonlinear toy network, NOT a physical atom/material model.
Run: python omega_info_03.py
"""
import numpy as np
import pandas as pd

def make_graph(rng, n=40, p=0.12):
    a = (rng.random((n, n)) < p).astype(float)
    a = np.triu(a, 1)
    a = a + a.T
    degree = a.sum(axis=1)
    for i in range(n):
        if degree[i] > 0:
            a[i] /= degree[i]
    return a

def trial(seed, coupling, frequency, probe_amp=0.2,
          n=40, channels=4, steps=1200, burn=400):
    rng = np.random.default_rng(seed)
    adjacency = make_graph(rng, n)
    gains = rng.uniform(0.7, 1.3, size=(n, channels))
    state = np.zeros((n, channels))
    output = np.zeros(steps)
    for t in range(steps):
        drive = probe_amp * np.sin(2 * np.pi * frequency * t)
        neighbor_state = adjacency @ state
        state = np.tanh(0.65 * state +
                        coupling * neighbor_state +
                        gains[:, 0] * drive[:, None] if False else
                        0.65 * state + coupling * neighbor_state)
        # Apply probe to channel 0 only; other channels remain unforced.
        state[:, 0] = np.tanh(
            0.65 * (state[:, 0] - coupling * neighbor_state[:, 0]) +
            coupling * neighbor_state[:, 0] + gains[:, 0] * drive
        )
        output[t] = state[:, 0].mean()
    y = output[burn:]
    tt = np.arange(burn, steps)
    s = np.sin(2 * np.pi * frequency * tt)
    c = np.cos(2 * np.pi * frequency * tt)
    amplitude = 2 * np.sqrt((np.mean(y * s))**2 + (np.mean(y * c))**2)
    return float(amplitude), float(np.mean(np.abs(y)))

def main():
    rows = []
    for coupling in [0.0, 0.15, 0.35, 0.60]:
        for frequency in [0.02, 0.05, 0.10, 0.20]:
            for rep in range(30):
                amp, mean_abs = trial(12000 + rep, coupling, frequency)
                rows.append([coupling, frequency, rep, amp, mean_abs])
    df = pd.DataFrame(rows, columns=[
        "coupling", "frequency_cycles_per_step", "rep",
        "response_amplitude", "mean_absolute_response"])
    df.to_csv("omega_info_03_raw.csv", index=False)
    print(df.groupby(["coupling", "frequency_cycles_per_step"]).agg(
        {c: ["mean", "std"] for c in
         ["response_amplitude", "mean_absolute_response"]}
    ).round(4))

if __name__ == "__main__":
    main()

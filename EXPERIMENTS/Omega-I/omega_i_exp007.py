"""Ω-I Experiment 007 — reproducible simulation.

Seed: 20261230
This script reproduces the 60-pair experiment summarized in
EXPERIMENTS/Omega-I/2026-12-30_Ω-I_Experiments_001-007.md.

Requirements: Python 3.10+, numpy, pandas.
"""
import numpy as np
import pandas as pd

SEED = 20261230
rng = np.random.default_rng(SEED)

D = 8
T = 160
N_PAIRS = 60
rho, eta, decay = 0.82, 0.012, 0.0012

Wbase = rng.normal(0, 0.15, (D, D))
Wbase *= min(1.0, 0.70 / np.linalg.norm(Wbase, 2))
U = rng.normal(0, 0.30, (D, 2))
V = np.eye(D) * 0.15

symbols = [
    np.array([1., 0.]), np.array([-1., 0.]),
    np.array([0., 1.]), np.array([0., -1.])
]
history_orders = [
    [0, 1, 2, 3], [0, 2, 1, 3],
    [0, 3, 2, 1], [1, 2, 3, 0]
]
environment_orders = [
    [0, 1, 2, 3], [2, 0, 3, 1],
    [3, 1, 0, 2], [1, 3, 2, 0]
]

def sequence(order, reps=T // 16):
    out = []
    for _ in range(reps):
        for k in order:
            out.extend([symbols[k].copy() for _ in range(4)])
    return out[:T]

def stabilize(W, limit=0.80):
    norm = np.linalg.norm(W, 2)
    return W * (limit / norm) if norm > limit else W

def train(seq, W):
    x = np.zeros(D)
    m = np.zeros(D)
    Wp = W.copy()
    for u in seq:
        xn = np.tanh(Wp @ x + U @ u + V @ m)
        Wp = stabilize((1 - decay) * Wp + eta * np.outer(xn, x))
        m = rho * m + (1 - rho) * xn
        x = xn
    return Wp

def run(seq, W):
    x = np.zeros(D)
    m = np.zeros(D)
    trace = []
    for u in seq:
        x = np.tanh(W @ x + U @ u + V @ m)
        m = rho * m + (1 - rho) * x
        trace.append(x.copy())
    return np.asarray(trace)

rows = []
for pair in range(N_PAIRS):
    W0 = stabilize(Wbase + rng.normal(0, 0.008, (D, D)))
    h1, h2 = pair % 4, (pair + 1) % 4
    W1 = train(sequence(history_orders[h1]), W0)
    W2 = train(sequence(history_orders[h2]), W0)

    # Same trained history, then different environmental adaptation.
    WA1, WA2 = W1.copy(), W1.copy()
    for block in range(4):
        WA1 = train(sequence(environment_orders[block], reps=10), WA1)
        WA2 = train(sequence(environment_orders[(block + 1) % 4], reps=10), WA2)
    common = sequence([0, 2, 1, 3], reps=10)
    same_past_different_env = np.mean(
        np.linalg.norm(run(common, WA1) - run(common, WA2), axis=1)
    )

    # Different histories, then the same environment for five blocks.
    WB1, WB2 = W1.copy(), W2.copy()
    shared_env = sequence([0, 1, 3, 2], reps=10)
    for _ in range(5):
        WB1 = train(shared_env, WB1)
        WB2 = train(shared_env, WB2)
    different_past_same_env = np.mean(
        np.linalg.norm(run(common, WB1) - run(common, WB2), axis=1)
    )

    # Deterministic reproducibility control: same past and same environment.
    WC1, WC2 = W1.copy(), W1.copy()
    for _ in range(5):
        WC1 = train(shared_env, WC1)
        WC2 = train(shared_env, WC2)
    same_past_same_env = np.mean(
        np.linalg.norm(run(common, WC1) - run(common, WC2), axis=1)
    )

    rows.append({
        "pair": pair + 1,
        "same_history_different_environment": same_past_different_env,
        "different_history_same_environment": different_past_same_env,
        "same_history_same_environment_control": same_past_same_env,
    })

results = pd.DataFrame(rows)
print(results.agg(["mean", "std", "min", "max"]).to_string())
results.to_csv("omega_i_exp007_results.csv", index=False)

"""Ω-INFO-05 exploratory resilience/recovery test.
Reproduces the 12-seed Kuramoto-network experiment in the companion report.
Requires numpy and pandas.
"""
import numpy as np
import pandas as pd

N, P, K, F, DT, STEPS = 24, 0.26, 0.45, 0.06, 0.08, 600

def graph(n, p, rng):
    upper = np.triu((rng.random((n, n)) < p).astype(float), 1)
    return upper + upper.T

def damage_random(a, fraction, rng):
    b = a.copy()
    edges = np.array(np.where(np.triu(b, 1))).T
    count = max(1, int(round(len(edges) * fraction)))
    for ix in rng.choice(len(edges), size=count, replace=False):
        i, j = edges[ix]; b[i, j] = b[j, i] = 0.0
    return b

def damage_targeted(a, fraction):
    b = a.copy()
    count = max(1, int(round(a.sum() / 2 * fraction)))
    for _ in range(count):
        degree = b.sum(axis=1)
        edges = np.array(np.where(np.triu(b, 1))).T
        scores = degree[edges[:, 0]] + degree[edges[:, 1]]
        i, j = edges[np.argmax(scores)]; b[i, j] = b[j, i] = 0.0
    return b

def rewire_same_edges(a, rng):
    n = len(a); m = int(a.sum() / 2)
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    b = np.zeros_like(a)
    for ix in rng.choice(len(pairs), size=m, replace=False):
        i, j = pairs[ix]; b[i, j] = b[j, i] = 1.0
    return b

def run(theta, a, omega, drive=1.0):
    degree = np.maximum(a.sum(axis=1), 1.0)
    recent = []
    for step in range(STEPS):
        t = step * DT
        phase_diff = theta[None, :] - theta[:, None]
        coupling = K * (a * np.sin(phase_diff)).sum(axis=1) / degree
        forcing = F * np.sin(drive * t - theta)
        theta = theta + DT * (omega + coupling + forcing)
        if step >= STEPS - 120:
            recent.append(abs(np.mean(np.exp(1j * theta))))
    return theta, float(np.mean(recent))

def main():
    rows = []
    for seed in range(12):
        rng = np.random.default_rng(500 + seed)
        a = graph(N, P, rng)
        omega = rng.normal(1.0, 0.20, N)
        theta = rng.uniform(-np.pi, np.pi, N)
        theta0, rb = run(theta.copy(), a, omega)
        ar = damage_random(a, 0.40, rng)
        tr, rr = run(theta0.copy(), ar, omega)
        _, rrestore = run(tr.copy(), a, omega)
        anew = rewire_same_edges(a, rng)
        _, rrewire = run(tr.copy(), anew, omega)
        at = damage_targeted(a, 0.40)
        tt, rt = run(theta0.copy(), at, omega)
        _, rtrestore = run(tt.copy(), a, omega)
        ts, rs = run(theta0.copy(), a, omega + 0.25, drive=1.25)
        _, rreturn = run(ts.copy(), a, omega, drive=1.0)
        rows.append(dict(seed=seed, edges=int(a.sum()/2), R_baseline=rb,
            R_random_damage=rr, R_restore_original=rrestore,
            R_rewire_equal_edges=rrewire, R_target_damage=rt,
            R_restore_after_target=rtrestore, R_environment_shift=rs,
            R_environment_restored=rreturn))
    out = pd.DataFrame(rows)
    out.to_csv("omega_info_05_results.csv", index=False)
    print(out.to_string(index=False))
    print(out.mean(numeric_only=True))

if __name__ == "__main__":
    main()

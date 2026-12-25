"""
Ω-INFO-16 — Scaffold, Mobile Memory, and Tissue Formation
Reproducible synthetic experiment. Python 3; dependencies: numpy, pandas, scipy.
Run: python omega_info_16.py
"""
import numpy as np
import pandas as pd
from scipy import stats
from pathlib import Path

N = 12
PHASES = [("A", 240), ("B", 240), ("A_return", 240)]
NOISES = [0.05, 0.15, 0.30]
SEEDS = range(16200, 16230)
METHODS = [
    "scaffold_only", "memory_only", "scaffold_memory",
    "scaffold_tissue", "shuffled_memory", "random_tissue", "uniform"
]
ROWS = np.arange(N)
OUT = Path(".")
S = np.zeros((N, N), float)

# Four local triads form the stable skeleton; weak bridges connect the triads.
for g in range(4):
    ids = [3*g, 3*g+1, 3*g+2]
    for i in ids:
        for j in ids:
            if i != j:
                S[i, j] = 1.0
for g in range(4):
    a = 3*g + 2
    b = 3*((g+1) % 4)
    S[a, b] = S[b, a] = 0.12
S = S / S.sum(axis=1, keepdims=True)

def targets(phase):
    if phase in ("A", "A_return"):
        return np.array([(i//3)*3 + ((i % 3 + 1) % 3) for i in range(N)])
    return np.array([((i//3 + 1) % 4)*3 + (i % 3) for i in range(N)])

def normmat(M):
    sums = M.sum(axis=1, keepdims=True)
    return np.divide(M, sums, out=np.full_like(M, 1.0/N), where=sums > 1e-12)

def softmax_rows(X):
    Z = X - X.max(axis=1, keepdims=True)
    E = np.exp(Z)
    return E / E.sum(axis=1, keepdims=True)

def make_observations(seed, noise):
    # Shared exogenous stream across methods: paired comparisons are fair.
    rng = np.random.default_rng(seed + int(noise*10000)*1000)
    obs = {}
    for phase, steps in PHASES:
        tgt = targets(phase)
        arr = np.tile(tgt, (steps, 1))
        flips = rng.random((steps, N)) < noise
        random_vals = rng.integers(0, N, size=(steps, N))
        arr[flips] = random_vals[flips]
        obs[phase] = arr
    return obs

def latency_to_threshold(hits, threshold, window=12):
    a = np.asarray(hits)
    for k in range(window-1, len(a)):
        if a[k-window+1:k+1].mean() >= threshold:
            return int(k-window+2)
    return len(a)

def run_one(seed, noise, method, obs):
    rng = np.random.default_rng(
        seed + int(noise*10000)*1000 + METHODS.index(method)*100000 + 777
    )
    memory = np.zeros((N, N), float)
    tissue = np.full((N, N), 1.0/N)
    random_tissue = rng.dirichlet(np.ones(N)*0.7, size=N)
    destination_permutations = np.array([rng.permutation(N) for _ in range(N)])

    metrics, overlaps, phase_hits = {}, {}, {}
    memory_enabled = method in (
        "memory_only", "scaffold_memory", "scaffold_tissue", "shuffled_memory"
    )
    tissue_enabled = method == "scaffold_tissue"
    memory_decay = 0.997
    tissue_learning_rate = 0.15

    for phase, steps in PHASES:
        hits, briers = [], []
        for t in range(steps):
            observed_next = obs[phase][t]

            if method == "scaffold_only":
                probabilities = S
            elif method == "memory_only":
                probabilities = normmat(memory)
            elif method == "scaffold_memory":
                probabilities = softmax_rows(0.03*S + 2.2*normmat(memory))
            elif method == "scaffold_tissue":
                probabilities = softmax_rows(0.03*S + 2.2*tissue)
            elif method == "shuffled_memory":
                shuffled = np.take_along_axis(
                    normmat(memory), destination_permutations, axis=1
                )
                probabilities = softmax_rows(0.03*S + 2.2*shuffled)
            elif method == "random_tissue":
                probabilities = softmax_rows(0.03*S + 2.2*random_tissue)
            else:
                probabilities = np.full((N, N), 1.0/N)

            prediction = probabilities.argmax(axis=1)
            hits.append(float(np.mean(prediction == observed_next)))
            one_hot = np.zeros((N, N))
            one_hot[ROWS, observed_next] = 1.0
            briers.append(float(np.mean(np.sum((probabilities-one_hot)**2, axis=1))))

            # Strict temporal order: prediction first, then memory/tissue update.
            if memory_enabled:
                memory *= memory_decay
                memory[ROWS, observed_next] += 1.0
                if tissue_enabled:
                    tissue = (
                        (1.0-tissue_learning_rate)*tissue
                        + tissue_learning_rate*normmat(memory)
                    )
                    tissue = normmat(tissue)

        phase_hits[phase] = hits
        metrics[phase+"_accuracy"] = float(np.mean(hits))
        metrics[phase+"_brier"] = float(np.mean(briers))
        target_edges = targets(phase)
        overlaps[phase+"_memory_overlap"] = (
            float(np.mean(memory.argmax(axis=1) == target_edges))
            if memory_enabled else np.nan
        )
        overlaps[phase+"_tissue_overlap"] = (
            float(np.mean(tissue.argmax(axis=1) == target_edges))
            if tissue_enabled else np.nan
        )
        # Scaffold is immutable by design; this is a construction invariant,
        # not an empirical claim that learned systems always preserve it.
        overlaps[phase+"_scaffold_integrity"] = 1.0

    threshold = max(0.50, 0.8*(1.0-noise))
    return {
        "seed": seed, "noise": noise, "method": method,
        **metrics, **overlaps,
        "B_adaptation_steps": latency_to_threshold(phase_hits["B"], threshold),
        "A_return_recovery_steps": latency_to_threshold(
            phase_hits["A_return"], threshold
        )
    }

def paired_comparison(raw, metric, method_a, method_b, noise):
    p = raw[(raw.noise == noise) & raw.method.isin([method_a, method_b])].pivot(
        index="seed", columns="method", values=metric
    )
    d = (p[method_a] - p[method_b]).dropna()
    se = stats.sem(d)
    ci = stats.t.interval(0.95, len(d)-1, loc=d.mean(), scale=se) if se > 0 else (d.mean(), d.mean())
    p_value = stats.ttest_rel(p.loc[d.index, method_a], p.loc[d.index, method_b]).pvalue
    return {
        "noise": noise, "metric": metric,
        "comparison": f"{method_a} - {method_b}", "n": len(d),
        "mean_delta": float(d.mean()), "ci_low": float(ci[0]),
        "ci_high": float(ci[1]), "p_value": float(p_value)
    }

def main():
    rows = []
    for noise in NOISES:
        for seed in SEEDS:
            observations = make_observations(seed, noise)
            for method in METHODS:
                rows.append(run_one(seed, noise, method, observations))
    raw = pd.DataFrame(rows)

    summary = (raw.groupby(["noise", "method"])
        .agg(
            A_accuracy=("A_accuracy", "mean"),
            B_accuracy=("B_accuracy", "mean"),
            A_return_accuracy=("A_return_accuracy", "mean"),
            A_brier=("A_brier", "mean"),
            B_brier=("B_brier", "mean"),
            A_return_brier=("A_return_brier", "mean"),
            B_adaptation_steps=("B_adaptation_steps", "mean"),
            A_return_recovery_steps=("A_return_recovery_steps", "mean"),
            A_memory_overlap=("A_memory_overlap", "mean"),
            B_memory_overlap=("B_memory_overlap", "mean"),
            A_return_memory_overlap=("A_return_memory_overlap", "mean"),
            A_tissue_overlap=("A_tissue_overlap", "mean"),
            B_tissue_overlap=("B_tissue_overlap", "mean"),
            A_return_tissue_overlap=("A_return_tissue_overlap", "mean"),
            scaffold_integrity=("A_return_scaffold_integrity", "mean")
        ).reset_index()
    )

    comparisons = []
    pairs = [
        ("scaffold_tissue", "scaffold_memory"),
        ("scaffold_memory", "memory_only"),
        ("memory_only", "scaffold_only"),
        ("shuffled_memory", "memory_only"),
        ("scaffold_tissue", "random_tissue")
    ]
    metrics = [
        "B_brier", "A_return_brier", "B_accuracy", "A_return_accuracy",
        "B_adaptation_steps", "A_return_recovery_steps"
    ]
    for noise in NOISES:
        for a, b in pairs:
            for metric in metrics:
                comparisons.append(paired_comparison(raw, metric, a, b, noise))
    comp = pd.DataFrame(comparisons)

    raw.to_csv(OUT/"omega_info_16_raw.csv", index=False)
    summary.to_csv(OUT/"omega_info_16_summary.csv", index=False)
    comp.to_csv(OUT/"omega_info_16_paired_comparisons.csv", index=False)
    pd.DataFrame(S).to_csv(OUT/"omega_info_16_scaffold.csv", index=False, header=False)
    print("Completed rows:", len(raw))
    print(summary.to_string(index=False))

if __name__ == "__main__":
    main()

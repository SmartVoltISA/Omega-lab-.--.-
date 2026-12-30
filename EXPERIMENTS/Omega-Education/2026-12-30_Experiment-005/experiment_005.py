import numpy as np
import pandas as pd
import json
from pathlib import Path

CAL = {"circuit": 0.50, "signal": 0.60, "graph": 0.40}

def sample_domain(domain, n, threshold=0.60, noise=0.0, rng=None):
    z = rng.integers(0, 2, size=(n, 12))
    if domain == "circuit":
        obs = z * 1.8 + rng.normal(0, 0.18, (n, 12))
        nuisance = rng.normal(0, 1, (n, 3))
        x = np.concatenate([obs, nuisance], axis=1)
        active = obs > CAL[domain]
    elif domain == "signal":
        obs = z * 0.9 + 0.35 + rng.normal(0, 0.12, (n, 12))
        nuisance = rng.normal(0, 0.7, (n, 5))
        x = np.concatenate([nuisance, obs], axis=1)
        active = obs > CAL[domain]
    elif domain == "graph":
        obs = z * 2.4 - 0.2 + rng.normal(0, 0.25, (n, 12))
        obs = obs[:, rng.permutation(12)]
        nuisance = rng.integers(0, 5, size=(n, 4)).astype(float)
        x = np.concatenate([obs, nuisance], axis=1)
        active = obs > CAL[domain]
    else:
        raise ValueError(domain)
    frac = active.mean(axis=1)
    y = (frac >= threshold).astype(int)
    flips = rng.random(n) < noise
    y = np.where(flips, 1-y, y)
    return x, y, frac

def best_threshold(frac, y):
    candidates = np.linspace(0.05, 0.95, 181)
    scores = np.array([np.mean((frac >= t) == y) for t in candidates])
    best = np.flatnonzero(scores == scores.max())
    idx = min(best, key=lambda i: abs(candidates[i] - 0.60))
    return float(candidates[idx])

def run_pair(seed, target_domain, noise=0.05, target_threshold=0.60):
    rng = np.random.default_rng(seed)
    _, sy, sf = sample_domain("circuit", 120, threshold=0.60, noise=noise, rng=rng)
    _, ty, tf = sample_domain(target_domain, 8, threshold=target_threshold, noise=noise, rng=rng)
    _, vy, vf = sample_domain(target_domain, 400, threshold=target_threshold, noise=0.0, rng=rng)
    source_t = best_threshold(sf, sy)
    target_t = best_threshold(tf, ty)
    transfer = np.mean((vf >= source_t) == vy)
    target_only = np.mean((vf >= target_t) == vy)
    majority = np.mean(np.full(400, int(np.mean(ty) >= 0.5)) == vy)
    return transfer, target_only, majority, source_t, target_t

def main():
    rows = []
    for target in ["signal", "graph"]:
        for noise in [0.0, 0.05, 0.10]:
            for i in range(300):
                a,b,c,st,tt = run_pair(100000 + int(noise*1000)*10000 + i, target, noise, 0.60)
                rows.append(dict(target=target, noise=noise, seed=i, transfer=a,
                                 target_only=b, majority=c, source_t=st, target_t=tt))
    for target, threshold in [("signal",0.35), ("graph",0.80)]:
        for i in range(300):
            a,b,c,st,tt = run_pair(300000+i, target, 0.05, threshold)
            rows.append(dict(target=target+"_changed_rule", noise=0.05, seed=i,
                             transfer=a, target_only=b, majority=c, source_t=st, target_t=tt))
    df = pd.DataFrame(rows)
    df.to_csv("raw_trials.csv", index=False)
    summary = {}
    for (target, noise), g in df.groupby(["target","noise"]):
        if target.endswith("_changed_rule"): continue
        summary[f"{target}_noise_{noise:.2f}"] = {
            "n_trials": int(len(g)),
            "transfer_mean": float(g.transfer.mean()),
            "target_only_mean": float(g.target_only.mean()),
            "majority_mean": float(g.majority.mean())
        }
    summary["changed_rule_controls"] = {}
    for target, g in df[df.target.str.endswith("_changed_rule")].groupby("target"):
        summary["changed_rule_controls"][target] = {
            "n_trials": int(len(g)),
            "transfer_mean": float(g.transfer.mean()),
            "target_only_mean": float(g.target_only.mean()),
            "majority_mean": float(g.majority.mean())
        }
    Path("summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    main()

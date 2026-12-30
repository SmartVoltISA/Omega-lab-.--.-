import numpy as np
import pandas as pd
import json
from pathlib import Path

N_BITS = 8
TRAIN_FRACTION = 0.25
SEEDS_PER_TASK = 300
TASKS = ["threshold", "parity", "band", "exact", "edge"]

def target_fn(kind, c):
    if kind == "threshold": return int(c >= 4)
    if kind == "parity": return int(c % 2 == 0)
    if kind == "band": return int(2 <= c <= 5)
    if kind == "exact": return int(c == 3)
    if kind == "edge": return int(c <= 1 or c >= 7)
    raise ValueError(kind)

def candidates(nbits):
    out = []
    for k in range(nbits + 1):
        out += [(f"threshold_ge_{k}", lambda c, k=k: int(c >= k)),
                (f"threshold_le_{k}", lambda c, k=k: int(c <= k)),
                (f"exact_{k}", lambda c, k=k: int(c == k))]
    out += [("parity_even", lambda c: int(c % 2 == 0)),
            ("parity_odd", lambda c: int(c % 2 == 1))]
    for lo in range(nbits + 1):
        for hi in range(lo, nbits + 1):
            out.append((f"band_{lo}_{hi}", lambda c, lo=lo, hi=hi: int(lo <= c <= hi)))
    return out

_ALL_X = np.array([[(i >> j) & 1 for j in range(N_BITS)] for i in range(2**N_BITS)], dtype=int)
_ALL_MASKS = [sum(int(v) << j for j, v in enumerate(row)) for row in _ALL_X]
_JACCARD = np.zeros((2**N_BITS, 2**N_BITS), dtype=float)
for i, a in enumerate(_ALL_MASKS):
    for j, b in enumerate(_ALL_MASKS):
        union = (a | b).bit_count()
        _JACCARD[i, j] = 0.0 if union == 0 else 1.0 - (a & b).bit_count() / union

def make_data(seed, kind=None, random_labels=False, noise=0.0):
    rng = np.random.default_rng(seed)
    X = np.array([[(i >> j) & 1 for j in range(N_BITS)] for i in range(2**N_BITS)], dtype=int)
    counts = X.sum(axis=1)
    y = rng.integers(0, 2, size=len(X)) if random_labels else np.array([target_fn(kind, int(c)) for c in counts], dtype=int)
    order = rng.permutation(len(X))
    n_train = int(len(X) * TRAIN_FRACTION)
    tr, te = order[:n_train], order[n_train:]
    y_train = y[tr].copy()
    flips = rng.random(len(tr)) < noise
    y_train[flips] = 1 - y_train[flips]
    perm = rng.permutation(N_BITS)
    tokens = [f"token_{j}" for j in range(N_BITS)]
    def encode_as_set(x):
        return frozenset(tokens[perm[j]] for j, bit in enumerate(x) if bit)
    train_sets = [encode_as_set(X[i]) for i in tr]
    test_sets = [encode_as_set(X[i]) for i in te]
    return rng, X, counts, y, tr, te, y_train, train_sets, test_sets, flips

def learn_and_score(seed, kind=None, random_labels=False, noise=0.0):
    rng, X, counts, y, tr, te, y_train, train_sets, test_sets, flips = make_data(seed, kind, random_labels, noise)
    scored = []
    for name, fn in candidates(N_BITS):
        pred_train = np.array([fn(int(counts[i])) for i in tr])
        scored.append((float(np.mean(pred_train == y_train)), name, fn))
    best = max(scored, key=lambda z: (z[0], -len(z[1])))
    omega_pred = np.array([best[2](len(s)) for s in test_sets])
    distances = _JACCARD[np.ix_(te, tr)]
    nearest = np.argsort(distances, axis=1)[:, :3]
    votes = y_train[nearest]
    knn_pred = (votes.sum(axis=1) > 1).astype(int)
    ties = votes.sum(axis=1) == 1
    if np.any(ties):
        knn_pred[ties] = rng.integers(0, 2, size=int(ties.sum()))
    majority_pred = np.full(len(te), int(np.mean(y_train) >= 0.5))
    return {"omega":float(np.mean(omega_pred == y[te])),"knn":float(np.mean(knn_pred == y[te])),"majority":float(np.mean(majority_pred == y[te])),"selected_rule":best[1],"training_fit":best[0],"n_train":len(tr),"n_test":len(te),"noise_flips":int(flips.sum())}

def bootstrap_ci(values, n_boot=10000, seed=42):
    rng=np.random.default_rng(seed)
    values=np.asarray(values,dtype=float)
    means=np.mean(rng.choice(values,(n_boot,len(values)),replace=True),axis=1)
    return [float(np.quantile(means,.025)),float(np.quantile(means,.975))]

def main(out_dir="."):
    out=Path(out_dir); out.mkdir(parents=True,exist_ok=True)
    structured_rows=[]; random_rows=[]
    for noise in (0.0,0.1):
        for task_index,task in enumerate(TASKS):
            for seed in range(SEEDS_PER_TASK):
                result=learn_and_score(seed+10000*task_index+int(noise*1000),kind=task,noise=noise)
                structured_rows.append({"task":task,"noise":noise,"seed":seed,**result})
        for seed in range(SEEDS_PER_TASK):
            result=learn_and_score(seed+70000+int(noise*1000),random_labels=True,noise=noise)
            random_rows.append({"noise":noise,"seed":seed,**result})
    structured=pd.DataFrame(structured_rows); random_control=pd.DataFrame(random_rows)
    structured.to_csv(out/"raw_structured_trials.csv",index=False)
    random_control.to_csv(out/"raw_random_control.csv",index=False)
    paired={}
    for noise in (0.0,0.1):
        per_seed=structured[structured.noise==noise].groupby("seed")[["omega","knn","majority"]].mean()
        d_knn=(per_seed.omega-per_seed.knn).to_numpy()
        d_maj=(per_seed.omega-per_seed.majority).to_numpy()
        paired[str(noise)]={"omega_minus_knn_mean":float(d_knn.mean()),"omega_minus_knn_ci95":bootstrap_ci(d_knn),"omega_minus_majority_mean":float(d_maj.mean()),"omega_minus_majority_ci95":bootstrap_ci(d_maj)}
    summary={"experiment":"Omega-Education / Omega-AI Experiment 004","domain_A":"ordered 8-bit binary vectors","domain_B":"unordered sets of tokens; token identities permuted independently per trial","tasks":TASKS,"train_fraction":TRAIN_FRACTION,"seeds_per_task_per_noise_condition":SEEDS_PER_TASK,"noise_conditions":[0.0,0.1],"negative_control":"random labels, 300 seeds per noise condition","omega_candidate_family":"count thresholds, lower/upper thresholds, exact counts, parity, contiguous count bands","comparators":["3-nearest-neighbour with Jaccard distance","training-label majority"],"structured_overall":{str(noise):{m:float(structured[structured.noise==noise][m].mean()) for m in ("omega","knn","majority")} for noise in (0.0,0.1)},"structured_by_task":{f"{task}|noise={noise}":{m:float(structured[(structured.task==task)&(structured.noise==noise)][m].mean()) for m in ("omega","knn","majority")} for task in TASKS for noise in (0.0,0.1)},"random_control":{str(noise):{m:float(random_control[random_control.noise==noise][m].mean()) for m in ("omega","knn","majority")} for noise in (0.0,0.1)},"paired_seed_differences":paired,"structured_trials":len(structured),"random_control_trials":len(random_control),"total_trials":len(structured)+len(random_control),"limitation":"The Omega learner is given a candidate family of count-based rules. This tests abstraction transfer across encodings, not unrestricted discovery."}
    (out/"summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    print(json.dumps(summary,indent=2))

if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--out",default=".")
    main(parser.parse_args().out)

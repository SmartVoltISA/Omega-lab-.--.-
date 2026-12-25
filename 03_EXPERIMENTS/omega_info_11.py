#!/usr/bin/env python3
"""Ω-INFO-11: online context discovery from an unlabeled interaction stream.

Causal order: observe cue -> retrieve/predict from memory -> observe response
-> update/create a context memory. Hidden context labels are used only for
offline scoring, never by the learner. This is an engineered-memory model.

Run: python omega_info_11.py
Requires numpy, pandas, scipy. Outputs seed-level results, summary,
paired comparisons, and context diagnostics.
"""
import numpy as np
import pandas as pd
from scipy import stats

SEEDS=range(31000,31060)
NOISES=(0.35,0.65,1.0)
ORDER=("A","B","A","C","D","C","A")
PER_BLOCK=50
DIM=4
NOVELTY_THRESHOLD=2.7
UPDATE_RATE=0.08

CUE={
 "A":np.array([0.,0.,0.,0.]),
 "B":np.array([4.,0.,0.,0.]),
 "C":np.array([8.,0.,0.,0.]),
 "D":np.array([8.9,0.1,0.,0.]),
}
RESPONSE={
 "A":np.array([1.,0.,0.,0.]),
 "B":np.array([0.,1.,0.,0.]),
 "C":np.array([0.,0.,1.,0.]),
 "D":np.array([0.,0.,0.,1.]),
}

def adjusted_rand(labels, predicted):
    labels=list(labels); predicted=list(predicted); n=len(labels)
    if n<2: return 1.0
    from collections import defaultdict
    a=defaultdict(int); b=defaultdict(int); cells=defaultdict(int)
    for x,y in zip(labels,predicted):
        a[x]+=1; b[y]+=1; cells[(x,y)]+=1
    choose2=lambda k:k*(k-1)/2
    sum_cells=sum(choose2(v) for v in cells.values())
    sum_a=sum(choose2(v) for v in a.values())
    sum_b=sum(choose2(v) for v in b.values())
    total=choose2(n)
    expected=sum_a*sum_b/total if total else 0
    maximum=.5*(sum_a+sum_b)
    denom=maximum-expected
    return (sum_cells-expected)/denom if abs(denom)>1e-12 else 1.0

def make_stream(seed, noise):
    rng=np.random.default_rng(seed)
    xs=[]; ys=[]; labels=[]; blocks=[]
    for bi,context in enumerate(ORDER):
        for _ in range(PER_BLOCK):
            xs.append(CUE[context]+rng.normal(0,noise,DIM))
            ys.append(RESPONSE[context]+rng.normal(0,noise,DIM))
            labels.append(context); blocks.append(bi)
    return np.asarray(xs),np.asarray(ys),np.asarray(labels),np.asarray(blocks)

def run_method(x,y,labels,blocks,method):
    centers=[]; memories=[]; counts=[]; assignments=[]
    global_mean=np.zeros(DIM); global_count=0
    preds=[]; sample_assignments=[]
    for cue,response in zip(x,y):
        # Retrieval happens before current response is available.
        if method=="none":
            prediction=np.zeros(DIM); selected=-1
        elif method=="global":
            prediction=global_mean.copy() if global_count else np.zeros(DIM)
            selected=-1
        else:
            if not centers:
                prediction=np.zeros(DIM); selected=-1
            else:
                distances=np.array([np.linalg.norm(cue-c) for c in centers])
                selected=int(np.argmin(distances))
                prediction=memories[selected].copy()
        preds.append(prediction)
        # The response arrives only now. It can update the selected memory
        # or create a new context when the cue is outside all known regions.
        if method=="global":
            global_count+=1
            global_mean+=(response-global_mean)/global_count
        elif method=="online_context":
            if not centers:
                centers.append(cue.copy()); memories.append(response.copy())
                counts.append(1); selected=0
                sample_assignments.append(selected)
            else:
                distances=np.array([np.linalg.norm(cue-c) for c in centers])
                nearest=int(np.argmin(distances))
                if distances[nearest]>NOVELTY_THRESHOLD:
                    centers.append(cue.copy()); memories.append(response.copy())
                    counts.append(1); selected=len(centers)-1
                else:
                    selected=nearest; counts[selected]+=1
                    centers[selected]=(1-UPDATE_RATE)*centers[selected]+UPDATE_RATE*cue
                    memories[selected]=(1-UPDATE_RATE)*memories[selected]+UPDATE_RATE*response
            sample_assignments.append(selected)
    mse=np.mean((np.asarray(preds)-y)**2,axis=1)
    ari=adjusted_rand(labels,sample_assignments) if method=="online_context" else np.nan
    k=len(centers) if method=="online_context" else 1
    return mse,ari,k

def run_seed(seed,noise):
    x,y,labels,blocks=make_stream(seed,noise)
    rows=[]
    for method in ("no_memory","global_memory","online_context"):
        key={"no_memory":"none","global_memory":"global","online_context":"online_context"}[method]
        mse,ari,k=run_method(x,y,labels,blocks,key)
        for block,context in enumerate(ORDER):
            mask=blocks==block
            rows.append(dict(seed=seed,noise_sd=noise,method=method,block=block,
                context=context,mse=float(mse[mask].mean()),ari=ari,discovered_contexts=k))
    return rows

def main():
    rows=[]
    for noise in NOISES:
        for seed in SEEDS:
            rows.extend(run_seed(seed,noise))
    frame=pd.DataFrame(rows)
    summary=(frame.groupby(["noise_sd","method","context"],as_index=False)
        .agg(mean_mse=("mse","mean"),sd_mse=("mse","std"),
             mean_ari=("ari","mean"),mean_discovered_contexts=("discovered_contexts","mean")))
    diagnostics=(frame[frame.method=="online_context"].groupby(["noise_sd"],as_index=False)
        .agg(mean_ari=("ari","mean"),sd_ari=("ari","std"),
             mean_discovered_contexts=("discovered_contexts","mean"),
             sd_discovered_contexts=("discovered_contexts","std")))
    per_seed=frame.groupby(["noise_sd","seed","method"],as_index=False).mse.mean()
    wide=per_seed.pivot(index=["noise_sd","seed"],columns="method",values="mse").reset_index()
    comparisons=[]
    for noise in NOISES:
        sub=wide[wide.noise_sd==noise]
        for baseline in ("no_memory","global_memory"):
            # Positive reduction means online context memory has lower MSE.
            diff=sub[baseline]-sub["online_context"]
            ci=stats.t.interval(.95,len(diff)-1,loc=diff.mean(),scale=stats.sem(diff))
            _,p=stats.ttest_rel(sub[baseline],sub["online_context"])
            comparisons.append(dict(noise_sd=noise,comparison="online_context_vs_"+baseline,
                mean_mse_reduction=diff.mean(),ci95_low=ci[0],ci95_high=ci[1],
                p_value=p,n=len(diff)))
    comp=pd.DataFrame(comparisons)
    frame.to_csv("omega_info_11_seed_results.csv",index=False)
    summary.to_csv("omega_info_11_summary.csv",index=False)
    diagnostics.to_csv("omega_info_11_context_diagnostics.csv",index=False)
    comp.to_csv("omega_info_11_paired_comparisons.csv",index=False)
    print(summary.to_string(index=False))
    print("\nContext diagnostics\n",diagnostics.to_string(index=False))
    print("\nPaired comparisons\n",comp.to_string(index=False))

if __name__=="__main__": main()

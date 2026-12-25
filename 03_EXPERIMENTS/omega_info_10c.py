#!/usr/bin/env python3
"""Ω-INFO-10C: unsupervised context inference + context-indexed engineered memory.
Run: python omega_info_10c.py
Requires numpy, pandas, scipy. Writes seed results, summary, context diagnostics,
and paired comparisons. Synthetic model; not emergent or biological memory.
"""
import numpy as np, pandas as pd
from scipy import stats
N,M=24,48
P=N*(N-1)//2
SEEDS=range(21000,21060)
NOISES=(0.5,1.5,3.5,5.0)
PHASES=(("A1","A"),("B","B"),("A2","A"))
D,STEPS,BATCH,LR=6,160,16,0.11
DECAY,NOVELTY,MIN_MARGIN=0.10,2.3,0.45
CENTERS={"A":np.array([-1.6,-.96,-.32,.32,.96,1.6]),
         "B":np.array([1.6,-.96,.32,-1.6,.96,-.32])}

def sig(x): return 1/(1+np.exp(-np.clip(x,-30,30)))
def graph(rng,avoid=None):
    order=rng.permutation(P)
    if avoid is None: chosen=order[:M]
    else: chosen=np.array([x for x in order if x not in set(avoid.tolist())][:M])
    return np.sort(chosen)
def prior_weights(p):
    p=np.clip(p,.02,.98); return .65*np.log(p/(1-p))
def overlap(w,target):
    pred=np.argpartition(w,-M)[-M:]
    return len(set(pred)&set(target))/M
def train(rng,target,prior):
    w=prior_weights(prior); ts=set(target.tolist())
    neg=np.array([i for i in range(P) if i not in ts]); hist=[]
    for step in range(1,STEPS+1):
        pos=rng.choice(target,size=BATCH//2,replace=True)
        ns=rng.choice(neg,size=BATCH//2,replace=True)
        w[pos]+=.11*(1-sig(w[pos])); w[ns]-=.11*sig(w[ns])
        if step%4==0: hist.append((step,overlap(w,target)))
    return w,hist
def hit(hist):
    vals=[v for _,v in hist]
    for i in range(len(vals)-2):
        if all(v>=.70 for v in vals[i:i+3]): return hist[i][0]
    return np.nan
def trace(w):
    z=(w-w.mean())/(w.std()+1e-8); return sig(z)
def infer(cues):
    prot=[]; ids=[]; confs=[]
    for cue in cues:
        if not prot:
            prot.append(cue.copy()); ids.append(0); confs.append(1.); continue
        ds=np.array([np.linalg.norm(cue-p) for p in prot]); order=np.argsort(ds); near=int(order[0])
        if ds[near]>NOVELTY and len(prot)<2:
            prot.append(cue.copy()); ids.append(1); confs.append(1.)
        else:
            margin=ds[order[1]]-ds[order[0]] if len(order)>1 else np.inf
            conf=float(margin/(margin+1)) if np.isfinite(margin) else 1.
            ids.append(-1 if margin<MIN_MARGIN else near); confs.append(conf)
            if margin>=MIN_MARGIN: prot[near]=.85*prot[near]+.15*cue
    return ids,confs
def run_seed(seed,noise):
    gr=np.random.default_rng(seed); ga=graph(gr); gb=graph(gr,ga)
    cr=np.random.default_rng(seed+500000+int(noise*100))
    cues=[CENTERS[c]+cr.normal(0,noise,size=(12,D)).mean(axis=0) for _,c in PHASES]
    ids,conf=infer(cues); true=(0,1,0); cue_rows=[]
    for i,(phase,c) in enumerate(PHASES):
        cue_rows.append(dict(seed=seed,cue_noise_sd=noise,phase=phase,true_context=c,
            inferred_context=ids[i],context_correct=int(ids[i]==true[i]),confidence=conf[i]))
    rows=[]
    for method in ("no_memory","global_static","inferred_dynamic","misassigned_context","oracle_context"):
        rng=np.random.default_rng(seed+700000)
        mem={0:np.full(P,.5),1:np.full(P,.5)}; glob=np.full(P,.5)
        for i,(phase,c) in enumerate(PHASES):
            target=ga if c=="A" else gb; assigned=ids[i]
            if method=="no_memory": prior=np.full(P,.5)
            elif method=="global_static": prior=glob.copy()
            elif method=="inferred_dynamic": prior=mem[assigned].copy() if assigned in (0,1) else np.full(P,.5)
            elif method=="misassigned_context": prior=mem[1-assigned].copy() if assigned in (0,1) else np.full(P,.5)
            else:
                prior=np.full(P,.5); prior[target]=.97
            w,h=train(rng,target,prior); learned=trace(w)
            rows.append(dict(seed=seed,cue_noise_sd=noise,method=method,phase=phase,
                true_context=c,inferred_context=assigned,context_correct=int(assigned==true[i]),
                context_confidence=conf[i],steps_to_criterion=hit(h),final_overlap=h[-1][1]))
            if method=="global_static": glob=(1-DECAY)*glob+DECAY*learned
            elif method in ("inferred_dynamic","misassigned_context") and assigned in (0,1):
                mem[assigned]=(1-DECAY)*mem[assigned]+DECAY*learned
                mem[1-assigned]*=(1-DECAY)
    return rows,cue_rows
def compare(frame):
    out=[]
    for noise in NOISES:
        a=frame[(frame.cue_noise_sd==noise)&(frame.phase=="A2")].pivot(index="seed",columns="method",values="steps_to_criterion")
        for method in ("inferred_dynamic","global_static","misassigned_context"):
            d=a.no_memory-a[method]; ci=stats.t.interval(.95,len(d)-1,loc=d.mean(),scale=stats.sem(d)); _,p=stats.ttest_rel(a.no_memory,a[method])
            out.append(dict(cue_noise_sd=noise,phase="A2",comparison=method+" vs no_memory",
                mean_steps_saved=d.mean(),ci95_low=ci[0],ci95_high=ci[1],p_value=p,n=len(d)))
        b=frame[(frame.cue_noise_sd==noise)&(frame.phase=="B")].pivot(index="seed",columns="method",values="steps_to_criterion")
        d=b.no_memory-b.global_static; ci=stats.t.interval(.95,len(d)-1,loc=d.mean(),scale=stats.sem(d)); _,p=stats.ttest_rel(b.no_memory,b.global_static)
        out.append(dict(cue_noise_sd=noise,phase="B",comparison="global_static vs no_memory",
            mean_steps_saved=d.mean(),ci95_low=ci[0],ci95_high=ci[1],p_value=p,n=len(d)))
    return pd.DataFrame(out)
def main():
    rows=[]; cues=[]
    for noise in NOISES:
        for seed in SEEDS:
            r,c=run_seed(seed,noise); rows+=r; cues+=c
    f=pd.DataFrame(rows); c=pd.DataFrame(cues)
    s=f.groupby(["cue_noise_sd","method","phase"],as_index=False).agg(
        mean_steps=("steps_to_criterion","mean"),sd_steps=("steps_to_criterion","std"),
        mean_final_overlap=("final_overlap","mean"),context_accuracy=("context_correct","mean"),n=("seed","count"))
    q=compare(f)
    f.to_csv("omega_info_10c_seed_results.csv",index=False)
    s.to_csv("omega_info_10c_summary.csv",index=False)
    c.to_csv("omega_info_10c_context_diagnostics.csv",index=False)
    q.to_csv("omega_info_10c_paired_comparisons.csv",index=False)
    print(s.to_string(index=False)); print(c.groupby(["cue_noise_sd","phase"]).context_correct.mean())
    print(q.to_string(index=False))
if __name__=="__main__": main()

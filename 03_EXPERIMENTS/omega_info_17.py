import numpy as np
import pandas as pd
from scipy import stats
import os

N=12
A_GROUPS=[[0,1,2],[3,4,5],[6,7,8],[9,10,11]]
B_GROUPS=[[0,3,6],[1,4,7],[2,5,8],[9,10,11]]
def edges_from_groups(groups):
    es=set()
    for g in groups:
        for i in range(len(g)):
            for j in range(i+1,len(g)):
                es.add(tuple(sorted((g[i],g[j]))))
    return sorted(es)
A_EDGES=edges_from_groups(A_GROUPS)
B_EDGES=edges_from_groups(B_GROUPS)
EDGES=sorted(set(A_EDGES)|set(B_EDGES))
A_ONLY=sorted(set(A_EDGES)-set(B_EDGES))
B_ONLY=sorted(set(B_EDGES)-set(A_EDGES))
A_IDX=np.array([EDGES.index(e) for e in A_ONLY])
B_IDX=np.array([EDGES.index(e) for e in B_ONLY])
BASE=0.18

def generate_activity(rng, groups, noise):
    x=np.zeros(N,dtype=float)
    for g in groups:
        z = rng.random() < 0.42
        for node in g:
            if rng.random() < noise:
                x[node] = float(rng.random() < 0.42)
            else:
                x[node] = float(z)
    return x

def obs_edges(x):
    return np.array([x[i]*x[j] for i,j in EDGES],dtype=float)

def update_trace(w, obs, eta, decay, shuffled=False, rng=None):
    if shuffled:
        obs=obs[rng.permutation(len(obs))]
    return np.clip(w + eta*(obs-w) - decay*(w-BASE), 0.0, 1.0)

def mean_excess(w, idx):
    return float(np.mean(np.asarray(w)[idx]-BASE))

def run_one(seed, noise):
    rng=np.random.default_rng(seed)
    M=np.full(len(EDGES),BASE); T=np.full(len(EDGES),BASE)
    TF=np.full(len(EDGES),BASE); TS=np.full(len(EDGES),BASE)
    for _ in range(240):
        obs=obs_edges(generate_activity(rng,A_GROUPS,noise))
        M=update_trace(M,obs,.16,.075)
        T=update_trace(T,obs,.003,.0001)
        TF=update_trace(TF,obs,.035,.075)
        TS=update_trace(TS,obs,.003,.0001,shuffled=True,rng=rng)
    pre={"memory_fast":mean_excess(M,A_IDX),"tissue_slow":mean_excess(T,A_IDX),
         "tissue_fast":mean_excess(TF,A_IDX),"shuffled_tissue":mean_excess(TS,A_IDX)}
    for _ in range(240):
        obs=obs_edges(generate_activity(rng,B_GROUPS,noise))
        M=update_trace(M,obs,.16,.075)
        T=update_trace(T,obs,.003,.0001)
        TF=update_trace(TF,obs,.035,.075)
        TS=update_trace(TS,obs,.003,.0001,shuffled=True,rng=rng)
    for _ in range(360):
        M=np.clip(M-.075*(M-BASE),0,1)
        T=np.clip(T-.0001*(T-BASE),0,1)
        TF=np.clip(TF-.075*(TF-BASE),0,1)
        TS=np.clip(TS-.0001*(TS-BASE),0,1)
    after={"memory_fast":M.copy(),"tissue_slow":T.copy(),
           "tissue_fast":TF.copy(),"shuffled_tissue":TS.copy()}
    out=[]
    for method in ["scaffold_only","memory_fast","tissue_slow","tissue_fast","shuffled_tissue"]:
        w=np.full(len(EDGES),BASE) if method=="scaffold_only" else after[method]
        a=mean_excess(w,A_IDX); b=mean_excess(w,B_IDX)
        out.append(dict(seed=seed,noise=noise,method=method,phase="after_gap",
            A_edge_excess=a,B_edge_excess=b,selectivity_A_minus_B=a-b,
            A_retention_ratio=(0.0 if method=="scaffold_only" or pre.get(method,0)<=1e-9 else a/pre[method]),
            recovery_steps=np.nan))
    histories={m:[] for m in ["memory_fast","tissue_slow","tissue_fast","shuffled_tissue"]}
    for step in range(1,121):
        obs=obs_edges(generate_activity(rng,A_GROUPS,noise))
        M=update_trace(M,obs,.16,.075)
        T=update_trace(T,obs,.003,.0001)
        TF=update_trace(TF,obs,.035,.075)
        TS=update_trace(TS,obs,.003,.0001,shuffled=True,rng=rng)
        for method,w in [("memory_fast",M),("tissue_slow",T),("tissue_fast",TF),("shuffled_tissue",TS)]:
            histories[method].append((mean_excess(w,A_IDX),mean_excess(w,B_IDX)))
    for method in ["scaffold_only","memory_fast","tissue_slow","tissue_fast","shuffled_tissue"]:
        if method=="scaffold_only":
            a=b=sel=0.0; rec=120
        else:
            vals=np.asarray(histories[method])
            a=float(np.mean(vals[-10:,0])); b=float(np.mean(vals[-10:,1])); sel=a-b
            target=.8*pre[method]
            hits=np.where(vals[:,0]>=target)[0] if target>1e-8 else np.array([0])
            rec=int(hits[0]+1) if len(hits) else 120
        out.append(dict(seed=seed,noise=noise,method=method,phase="return_A",
            A_edge_excess=a,B_edge_excess=b,selectivity_A_minus_B=sel,
            A_retention_ratio=np.nan,recovery_steps=rec))
    return out

def paired(df, noise, phase, method_a, method_b, metric):
    p=df[(df.noise==noise)&(df.phase==phase)&df.method.isin([method_a,method_b])].pivot(
        index="seed",columns="method",values=metric).dropna()
    d=p[method_a]-p[method_b]; n=len(d); se=stats.sem(d)
    ci=stats.t.interval(.95,n-1,loc=float(d.mean()),scale=se) if se>0 else (float(d.mean()),float(d.mean()))
    pv=float(stats.ttest_rel(p[method_a],p[method_b]).pvalue) if np.std(d)>0 else 1.0
    return dict(noise=noise,phase=phase,comparison=f"{method_a} - {method_b}",
        metric=metric,n=n,mean_delta=float(d.mean()),ci_low=float(ci[0]),ci_high=float(ci[1]),p_value=pv)

def main(outdir="."):
    rows=[]
    for noise in [0.05,0.15,0.30]:
        for seed in range(17100,17160): rows.extend(run_one(seed,noise))
    raw=pd.DataFrame(rows)
    summary=raw.groupby(["noise","method","phase"]).agg(
        A_edge_excess_mean=("A_edge_excess","mean"),A_edge_excess_sd=("A_edge_excess","std"),
        B_edge_excess_mean=("B_edge_excess","mean"),selectivity_mean=("selectivity_A_minus_B","mean"),
        A_retention_ratio_mean=("A_retention_ratio","mean"),recovery_steps_mean=("recovery_steps","mean")).reset_index()
    comparisons=[]
    for noise in [0.05,0.15,0.30]:
        for phase,a,b,metric in [
            ("after_gap","tissue_slow","memory_fast","A_edge_excess"),
            ("after_gap","tissue_slow","tissue_fast","A_edge_excess"),
            ("after_gap","tissue_slow","shuffled_tissue","selectivity_A_minus_B"),
            ("return_A","tissue_slow","shuffled_tissue","selectivity_A_minus_B"),
            ("return_A","tissue_slow","memory_fast","recovery_steps")]:
            comparisons.append(paired(raw,noise,phase,a,b,metric))
    diag=raw[raw.phase=="after_gap"][["seed","noise","method","A_edge_excess","B_edge_excess","selectivity_A_minus_B","A_retention_ratio"]].copy()
    os.makedirs(outdir,exist_ok=True)
    raw.to_csv(os.path.join(outdir,"omega_info_17_raw.csv"),index=False)
    summary.to_csv(os.path.join(outdir,"omega_info_17_summary.csv"),index=False)
    pd.DataFrame(comparisons).to_csv(os.path.join(outdir,"omega_info_17_paired_comparisons.csv"),index=False)
    diag.to_csv(os.path.join(outdir,"omega_info_17_retention_diagnostics.csv"),index=False)
    print("rows",len(raw),"streams",raw.seed.nunique()*raw.noise.nunique())
    print(summary.to_string(index=False))
    print(pd.DataFrame(comparisons).to_string(index=False))

if __name__=="__main__":
    import sys
    main(sys.argv[1] if len(sys.argv)>1 else ".")

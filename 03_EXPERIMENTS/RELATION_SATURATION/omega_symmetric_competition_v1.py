"""Symmetric competition baselines for relation saturation (Ω).
Run with Python, NumPy and pandas: python omega_symmetric_competition_v1.py
"""
import numpy as np
import pandas as pd

def gini(values):
    x=np.sort(np.asarray(values,dtype=float))
    if len(x)==0 or x.sum()==0: return 0.0
    n=len(x)
    return float(2*np.sum(np.arange(1,n+1)*x)/(n*x.sum())-(n+1)/n)

def global_pool_run(n,target_edges,seed):
    rng=np.random.default_rng(seed); edges=set(); degree=np.zeros(n,dtype=int); attempts=0
    while len(edges)<target_edges:
        a,b=map(int,rng.choice(n,2,replace=False)); e=(min(a,b),max(a,b)); attempts+=1
        if e in edges: continue
        edges.add(e); degree[a]+=1; degree[b]+=1
    return {"model":"global_pool","N":n,"capacity":target_edges,"seed":seed,
            "edges":len(edges),"degree_mean":degree.mean(),"degree_sd":degree.std(),
            "degree_gini":gini(degree),"max_degree":int(degree.max()),
            "isolated":int((degree==0).sum()),"attempts":attempts}

def equal_local_cap_run(n,cap,seed,attempts_limit=20000):
    rng=np.random.default_rng(seed); adjacency=[set() for _ in range(n)]
    degree=np.zeros(n,dtype=int); accepted=rejected=0
    for _ in range(attempts_limit):
        a,b=map(int,rng.choice(n,2,replace=False)); e=(min(a,b),max(a,b))
        if e in adjacency[a]: continue
        if degree[a]<cap and degree[b]<cap:
            adjacency[a].add(e); adjacency[b].add(e); degree[a]+=1; degree[b]+=1; accepted+=1
        else: rejected+=1
    return {"model":"equal_local_cap","N":n,"capacity":cap,"seed":seed,
            "edges":int(degree.sum()//2),"degree_mean":degree.mean(),"degree_sd":degree.std(),
            "degree_gini":gini(degree),"max_degree":int(degree.max()),
            "isolated":int((degree==0).sum()),"at_cap":int((degree==cap).sum()),
            "accepted":accepted,"rejected":rejected}

def main():
    rows=[]
    for n,avg_degree in [(30,2),(30,5),(100,2),(100,5),(300,2),(300,5)]:
        for seed in range(40):
            rows.append(global_pool_run(n,int(n*avg_degree/2),seed))
    for n,cap in [(30,4),(100,4),(300,4),(30,8),(100,8),(300,8)]:
        for seed in range(40):
            rows.append(equal_local_cap_run(n,cap,seed))
    df=pd.DataFrame(rows)
    summary=df.groupby(["model","N","capacity"]).agg(
        runs=("seed","count"),edges=("edges","mean"),degree_mean=("degree_mean","mean"),
        degree_sd=("degree_sd","mean"),degree_gini=("degree_gini","mean"),
        max_degree=("max_degree","mean"),isolated=("isolated","mean")).reset_index()
    print(summary.to_string(index=False,float_format=lambda x:f"{x:.4f}"))

if __name__=="__main__": main()

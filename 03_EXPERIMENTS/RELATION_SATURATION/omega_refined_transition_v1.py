#!/usr/bin/env python3
"""Ω Experiment 20: refined resource/feedback transition map.

Dependencies: numpy, pandas.
N=60, degree cap=4; M={72,78,84,90,96};
alpha=1.0..2.0 by 0.1; 20 seeds; 20,000 successful rewirings/run.
"""
import random
import numpy as np
import pandas as pd

N, CAP = 60, 4
M_LEVELS = [72, 78, 84, 90, 96]
ALPHAS = [round(1.0 + 0.1*i, 1) for i in range(11)]
SEEDS, STEPS = 20, 20_000
GINI_LIMIT, L2_LIMIT = 0.15, 0.05

def gini(degrees):
    x = sorted(degrees)
    n, total = len(x), sum(x)
    return 0.0 if total == 0 else sum((2*i-n-1)*v for i,v in enumerate(x,1))/(n*total)

class Graph:
    def __init__(self):
        self.adj = [set() for _ in range(N)]
    def add(self,u,v):
        self.adj[u].add(v); self.adj[v].add(u)
    def remove(self,u,v):
        self.adj[u].remove(v); self.adj[v].remove(u)
    def edge_count(self):
        return sum(map(len,self.adj))//2
    def components(self):
        seen=set(); count=0
        for s in range(N):
            if s not in seen:
                count+=1; seen.add(s); stack=[s]
                while stack:
                    u=stack.pop()
                    for v in self.adj[u]:
                        if v not in seen:
                            seen.add(v); stack.append(v)
        return count

def build(seed,m):
    rng=random.Random(seed); g=Graph()
    pairs=[(u,v) for u in range(N) for v in range(u+1,N)]
    rng.shuffle(pairs)
    for u,v in pairs:
        if g.edge_count() >= m: break
        if len(g.adj[u]) < CAP and len(g.adj[v]) < CAP:
            g.add(u,v)
    assert g.edge_count()==m
    return g

def step(g,alpha,rng):
    degrees=[len(a) for a in g.adj]
    donors=[u for u,d in enumerate(degrees) if d>0]
    if not donors: return False
    u=rng.choices(donors,weights=[(degrees[u]+1)**alpha for u in donors],k=1)[0]
    v=rng.choice(tuple(g.adj[u]))
    receivers=[w for w in range(N) if w not in (u,v)
               and degrees[w]<CAP and w not in g.adj[v]]
    if not receivers: return False
    w=rng.choices(receivers,weights=[(CAP-degrees[w])**alpha for w in receivers],k=1)[0]
    g.remove(u,v); g.add(w,v)
    return True

def measure(g):
    degrees=[len(a) for a in g.adj]
    adjacency=np.zeros((N,N))
    for u in range(N):
        for v in g.adj[u]: adjacency[u,v]=1.0
    eig=np.linalg.eigvalsh(np.diag(degrees)-adjacency)
    components=g.components()
    isolated=sum(d==0 for d in degrees)
    inequality=gini(degrees)
    lambda2=float(eig[1])
    return {
        "edges":g.edge_count(),
        "gini":inequality,
        "components":components,
        "isolated":isolated,
        "lambda2":lambda2,
        "max_degree":max(degrees),
        "regime":int(components==1 and isolated==0
                     and inequality<=GINI_LIMIT and lambda2>=L2_LIMIT)
    }

def run(m,alpha,seed):
    g=build(seed,m); rng=random.Random(seed+900001)
    successful=attempts=0
    while successful<STEPS and attempts<STEPS*100:
        attempts+=1
        if step(g,alpha,rng): successful+=1
    if successful != STEPS:
        raise RuntimeError(f"short run: M={m}, alpha={alpha}, seed={seed}, steps={successful}")
    result=measure(g)
    assert result["edges"]==m and result["max_degree"]<=CAP
    return result

def main():
    rows=[]
    for alpha in ALPHAS:
        for m in M_LEVELS:
            for seed_i in range(SEEDS):
                seed=202612260000+int(alpha*10)*100000+m*100+seed_i
                rows.append({"alpha":alpha,"M":m,"seed":seed_i,**run(m,alpha,seed)})
    df=pd.DataFrame(rows)
    assert len(df)==1100 and (df.edges==df.M).all() and (df.max_degree<=CAP).all()
    print("RUNS",len(df),"SUCCESSFUL_REWIRES",len(df)*STEPS)
    print("\nREGIME RATE")
    print(df.groupby(["alpha","M"]).regime.mean().unstack("M").round(2))
    print("\nMEAN METRICS")
    print(df.groupby(["alpha","M"])[["gini","components","isolated","lambda2"]].mean().round(4))
    df.to_csv("omega_experiment20_results.csv",index=False)

if __name__=="__main__":
    main()

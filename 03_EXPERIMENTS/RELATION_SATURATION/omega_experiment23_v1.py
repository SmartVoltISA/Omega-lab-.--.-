#!/usr/bin/env python3
"""Ω Experiment 23 reproducibility harness.
N=60, CAP=4; M={84,90}; alpha={1.8,2.0}; 10 seeds.
20k baseline successful rewires; perturb; 5k recovery rewires;
sample every 250 successful recovery rewires. Requires numpy.
"""
import random, csv
import numpy as np
N, CAP = 60, 4
M_VALUES, ALPHAS, SEEDS = (84, 90), (1.8, 2.0), 10
BASE_STEPS, RECOVERY_STEPS, SAMPLE_EVERY = 20_000, 5_000, 250

def components(adj):
    seen=set(); count=0
    for root in range(N):
        if root not in seen:
            count+=1; seen.add(root); stack=[root]
            while stack:
                u=stack.pop()
                for v in adj[u]:
                    if v not in seen: seen.add(v); stack.append(v)
    return count

def gini(ds):
    x=sorted(ds); n=len(x); total=sum(x)
    return 0.0 if total==0 else sum((2*i-n-1)*v for i,v in enumerate(x,1))/(n*total)

def measure(adj):
    ds=[len(a) for a in adj]; comp=components(adj); iso=sum(d==0 for d in ds)
    lam=0.0
    if comp==1:
        L=np.diag(np.asarray(ds,float))
        for u in range(N):
            for v in adj[u]: L[u,v]=-1.0
        lam=max(0.0,float(np.linalg.eigvalsh(L)[1]))
    gi=gini(ds)
    return dict(gini=gi,components=comp,isolates=iso,lambda2=lam,
                edges=sum(ds)//2,max_degree=max(ds),
                regime=int(comp==1 and iso==0 and gi<=0.15 and lam>=0.05))

def initialize(m,seed):
    rng=random.Random(seed); adj=[set() for _ in range(N)]
    pairs=[(u,v) for u in range(N) for v in range(u+1,N)]
    rng.shuffle(pairs); e=0
    for u,v in pairs:
        if len(adj[u])<CAP and len(adj[v])<CAP:
            adj[u].add(v); adj[v].add(u); e+=1
            if e==m: break
    if e!=m: raise RuntimeError("initialization failed")
    return adj

def rewire_step(adj,alpha,rng):
    ds=[len(a) for a in adj]
    donors=[u for u in range(N) if adj[u]]
    u=rng.choices(donors,weights=[(ds[u]+1)**alpha for u in donors],k=1)[0]
    v=rng.choice(tuple(adj[u]))
    receivers=[w for w in range(N) if w not in (u,v) and ds[w]<CAP and w not in adj[v]]
    if not receivers: return False
    w=rng.choices(receivers,weights=[(CAP-ds[w])**alpha for w in receivers],k=1)[0]
    adj[u].remove(v); adj[v].remove(u); adj[w].add(v); adj[v].add(w)
    return True

def run_steps(adj,alpha,rng,n):
    done=attempts=0
    while done<n and attempts<n*100:
        attempts+=1
        if rewire_step(adj,alpha,rng): done+=1
    if done!=n: raise RuntimeError(f"incomplete rewiring: {done}/{n}")

def topology_perturb(adj,fraction,rng):
    edges=[(u,v) for u in range(N) for v in adj[u] if u<v]
    k=round(len(edges)*fraction); rng.shuffle(edges)
    for u,v in edges[:k]:
        adj[u].remove(v); adj[v].remove(u)
    added=attempts=0
    while added<k and attempts<200_000:
        attempts+=1; u,v=rng.sample(range(N),2)
        if u>v: u,v=v,u
        if v not in adj[u] and len(adj[u])<CAP and len(adj[v])<CAP:
            adj[u].add(v); adj[v].add(u); added+=1
    if added!=k: raise RuntimeError("could not restore edge count")
    return k

def resource_loss(adj,fraction,rng):
    edges=[(u,v) for u in range(N) for v in adj[u] if u<v]
    k=round(len(edges)*fraction); rng.shuffle(edges)
    for u,v in edges[:k]:
        adj[u].remove(v); adj[v].remove(u)
    return k

def main():
    rows=[]
    for m in M_VALUES:
      for alpha in ALPHAS:
       for si in range(SEEDS):
        seed=202612290000+int(alpha*10)*100000+m*100+si
        base=initialize(m,seed)
        run_steps(base,alpha,random.Random(seed+1_000_000),BASE_STEPS)
        baseline=measure(base)
        branches=(("topology_fixed_resource",0.20),
                  ("permanent_resource_loss",0.10),
                  ("permanent_resource_loss",0.30))
        for mode,frac in branches:
            adj=[set(x) for x in base]
            salt=int(frac*1000)+(0 if mode=="topology_fixed_resource" else 50_000)
            prng=random.Random(seed+2_000_000+salt)
            k=(topology_perturb(adj,frac,prng) if mode=="topology_fixed_resource"
               else resource_loss(adj,frac,prng))
            rows.append(dict(M=m,alpha=alpha,seed=si,mode=mode,fraction=frac,
                checkpoint=0,rewires=0,perturbed_edges=k,baseline_regime=baseline["regime"],
                **measure(adj)))
            rng=random.Random(seed+3_000_000+salt)
            done=attempts=0
            while done<RECOVERY_STEPS and attempts<RECOVERY_STEPS*100:
                attempts+=1
                if rewire_step(adj,alpha,rng):
                    done+=1
                    if done%SAMPLE_EVERY==0:
                        rows.append(dict(M=m,alpha=alpha,seed=si,mode=mode,fraction=frac,
                            checkpoint=done//SAMPLE_EVERY,rewires=done,perturbed_edges=k,
                            baseline_regime=baseline["regime"],**measure(adj)))
            if done!=RECOVERY_STEPS: raise RuntimeError("recovery incomplete")
    with open("omega_experiment23_timeseries.csv","w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(f"rows={len(rows)} trajectories={len(M_VALUES)*len(ALPHAS)*SEEDS*3}")
    print(f"baseline_ops={len(M_VALUES)*len(ALPHAS)*SEEDS*BASE_STEPS}")
    print(f"recovery_ops={len(M_VALUES)*len(ALPHAS)*SEEDS*3*RECOVERY_STEPS}")

if __name__=="__main__": main()

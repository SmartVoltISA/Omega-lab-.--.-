#!/usr/bin/env python3
"""Omega-I Experiment 013: provenance and error propagation in a synthetic graph."""
import argparse, csv
from pathlib import Path
import numpy as np

def run(seed, n=100, p=.045, steps=8, source_count=1):
    rng=np.random.default_rng(seed)
    upper=np.triu(rng.random((n,n))<p,1)
    a=upper+upper.T
    for i in range(n):
        j=(i+1)%n
        a[i,j]=a[j,i]=1
    adj=[np.flatnonzero(a[i]).tolist() for i in range(n)]
    sources=[0] if source_count==1 else [0,n//2]
    naive=set(sources); threshold=set(sources); gate=set(sources)
    provenance=[set() for _ in range(n)]
    for origin,node in enumerate(sources): provenance[node].add(origin)
    rows=[]
    for step in range(steps+1):
        rows.append(dict(seed=seed,sources=source_count,step=step,
            naive_contaminated=len(naive),threshold2_contaminated=len(threshold),
            independent_gate_contaminated=len(gate)))
        if step==steps: break
        nn=set(naive); nt=set(threshold); ng=set(gate)
        for i,near in enumerate(adj):
            if i not in naive and any(j in naive for j in near): nn.add(i)
            if i not in threshold and sum(j in threshold for j in near)>=2: nt.add(i)
            origins=set()
            for j in near: origins.update(provenance[j])
            if i not in gate and len(origins)>=2: ng.add(i)
        npv=[set(x) for x in provenance]
        for i,near in enumerate(adj):
            for j in near: npv[i].update(provenance[j])
        naive,threshold,gate,provenance=nn,nt,ng,npv
    return rows

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--seeds',type=int,default=100)
    ap.add_argument('--nodes',type=int,default=100)
    ap.add_argument('--steps',type=int,default=8)
    ap.add_argument('--out',type=Path,default=Path('results'))
    args=ap.parse_args(); args.out.mkdir(parents=True,exist_ok=True)
    rows=[]
    for count in (1,2):
        for s in range(args.seeds):
            rows.extend(run(9000+s,args.nodes,steps=args.steps,source_count=count))
    with (args.out/'by_seed_step.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    fields=['sources','step','naive','threshold2','independent_gate']
    wide=[]
    for count in (1,2):
        for step in range(args.steps+1):
            row={'sources':count,'step':step}
            for policy,key in [('naive','naive_contaminated'),('threshold2','threshold2_contaminated'),('independent_gate','independent_gate_contaminated')]:
                group=[r[key] for r in rows if r['sources']==count and r['step']==step]
                row[policy]=float(np.mean(group))
            wide.append(row)
    with (args.out/'summary.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(wide)
if __name__=='__main__': main()

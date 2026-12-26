#!/usr/bin/env python3
"""Reproduce Ω Experiment 17 long-horizon trajectories."""
import random, math
import numpy as np
import pandas as pd
import networkx as nx

N, CAP, M = 60, 4, 96
KINDS = ["balanced", "centralized", "fragmented"]
ALPHAS = [0.0, 2.0]
SEEDS = 3
CHECKPOINTS = [0, 20000, 50000, 100000]

def gini(a):
    x=sorted(a); n=len(x); s=sum(x)
    return 0.0 if s==0 else sum((2*i-n-1)*v for i,v in enumerate(x,1))/(n*s)

def wc(items, weights, rng):
    z=rng.random()*sum(weights); c=0.0
    for item,w in zip(items,weights):
        c+=w
        if z<=c: return item
    return items[-1]

def initial(seed, kind):
    rng=random.Random(seed); adj=[set() for _ in range(N)]
    def add(u,v): adj[u].add(v); adj[v].add(u)
    if kind=="fragmented":
        for group in [list(range(20)),list(range(20,40)),list(range(40,60))]:
            pairs=[(u,v) for i,u in enumerate(group) for v in group[i+1:]]
            rng.shuffle(pairs); count=0
            for u,v in pairs:
                if count==32: break
                if len(adj[u])<CAP and len(adj[v])<CAP:
                    add(u,v); count+=1
    elif kind=="balanced":
        pairs=[(u,v) for u in range(N) for v in range(u+1,N)]
        rng.shuffle(pairs)
        for u,v in pairs:
            if sum(map(len,adj))//2==M: break
            if len(adj[u])<CAP and len(adj[v])<CAP: add(u,v)
    else:
        attempts=0
        while sum(map(len,adj))//2<M and attempts<200000:
            attempts+=1; nodes=list(range(N))
            u=wc(nodes,[(len(adj[x])+1)**1.5 for x in nodes],rng)
            cand=[v for v in nodes if v!=u and len(adj[u])<CAP
                  and len(adj[v])<CAP and v not in adj[u]]
            if cand:
                v=wc(cand,[(len(adj[x])+1)**1.5 for x in cand],rng)
                add(u,v)
    assert sum(map(len,adj))//2==M
    assert max(map(len,adj))<=CAP
    return adj

def move(adj, alpha, rng):
    degree=[len(x) for x in adj]
    donors=[u for u in range(N) if degree[u]>0]
    u=wc(donors,[(degree[u]+1)**alpha for u in donors],rng)
    v=rng.choice(tuple(adj[u]))
    receivers=[w for w in range(N) if w not in (u,v)
               and degree[w]<CAP and v not in adj[w]]
    if not receivers: return 0
    w=wc(receivers,[(CAP-degree[w])**alpha for w in receivers],rng)
    adj[u].remove(v); adj[v].remove(u)
    adj[w].add(v); adj[v].add(w)
    return 1

def evolve(adj, alpha, count, rng):
    done=tries=0
    while done<count and tries<count*30:
        tries+=1
        done+=move(adj,alpha,rng)
    return done

def measure(adj):
    graph=nx.Graph(); graph.add_nodes_from(range(N))
    for u in range(N):
        for v in adj[u]:
            if u<v: graph.add_edge(u,v)
    degree=[len(x) for x in adj]
    components=sorted((len(c) for c in nx.connected_components(graph)),reverse=True)
    eig=np.linalg.eigvalsh(nx.laplacian_matrix(graph).toarray().astype(float))
    assort=nx.degree_assortativity_coefficient(graph)
    communities=list(nx.community.greedy_modularity_communities(graph))
    modularity=nx.community.modularity(graph,communities) if len(communities)>1 else 0.0
    return {
        "gini":gini(degree), "isolated":degree.count(0),
        "components":len(components), "largest_component":components[0],
        "lambda2":max(0.0,float(eig[1])), "assortativity":assort,
        "modularity":modularity,
        "degree_hist":";".join(map(str,[degree.count(k) for k in range(CAP+1)])),
        "component_sizes":";".join(map(str,components))
    }

def main():
    rows=[]
    for kind in KINDS:
        for alpha in ALPHAS:
            for seed in range(SEEDS):
                adj=initial(91000+seed*17+len(kind)*101,kind)
                rng=random.Random(92000+seed*1009+int(alpha*10)+len(kind)*13)
                done=0
                for checkpoint in CHECKPOINTS:
                    if checkpoint>done:
                        done+=evolve(adj,alpha,checkpoint-done,rng)
                    rows.append({"kind":kind,"alpha":alpha,"seed":seed,
                                 "steps":done,**measure(adj)})
    df=pd.DataFrame(rows)
    summary=df.groupby(["kind","alpha","steps"]).agg(
        runs=("seed","count"),gini=("gini","mean"),
        isolated=("isolated","mean"),components=("components","mean"),
        lambda2=("lambda2","mean"),modularity=("modularity","mean"),
        assortativity=("assortativity","mean")).reset_index()
    print(summary.round(4).to_string(index=False))
    assert df.groupby(["kind","alpha","seed"]).steps.max().eq(100000).all()
    assert df.degree_hist.map(lambda s:sum(map(int,s.split(";")))).eq(N).all()
    assert df.degree_hist.map(lambda s:sum(i*int(v) for i,v in enumerate(s.split(";")))).eq(2*M).all()
    print("PASS: 18 trajectories reached 100,000 successful rewires; N, M and degree cap verified.")

if __name__=="__main__":
    main()

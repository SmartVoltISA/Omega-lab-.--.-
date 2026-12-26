#!/usr/bin/env python3
"""Ω Experiment 16: long-run convergence across initial graph classes."""
import random, math, statistics
import pandas as pd
import networkx as nx
import numpy as np

N, CAP, M = 60, 4, 96
ALPHAS = [0.0, 2.0]
KINDS = ["balanced", "centralized", "fragmented"]
SEEDS = 20
CHECKPOINTS = [0, 3000, 10000, 20000]

def gini(values):
    x=sorted(values); n=len(x); s=sum(x)
    return 0.0 if s==0 else sum((2*i-n-1)*v for i,v in enumerate(x,1))/(n*s)

def weighted_choice(items, weights, rng):
    total=sum(weights)
    if total<=0: return rng.choice(items)
    r=rng.random()*total; acc=0.0
    for item,w in zip(items,weights):
        acc+=w
        if r<=acc: return item
    return items[-1]

def initial_adjacency(seed, kind):
    rng=random.Random(seed)
    adj=[set() for _ in range(N)]
    def add(u,v):
        adj[u].add(v); adj[v].add(u)
    if kind=="fragmented":
        groups=[range(0,20),range(20,40),range(40,60)]
        for group in groups:
            nodes=list(group)
            pairs=[(u,v) for i,u in enumerate(nodes) for v in nodes[i+1:]]
            rng.shuffle(pairs); count=0
            for u,v in pairs:
                if count>=32: break
                if len(adj[u])<CAP and len(adj[v])<CAP:
                    add(u,v); count+=1
    elif kind=="balanced":
        pairs=[(u,v) for u in range(N) for v in range(u+1,N)]
        rng.shuffle(pairs)
        for u,v in pairs:
            if sum(map(len,adj))//2>=M: break
            if len(adj[u])<CAP and len(adj[v])<CAP: add(u,v)
    elif kind=="centralized":
        attempts=0
        while sum(map(len,adj))//2<M and attempts<200000:
            attempts+=1
            nodes=list(range(N))
            u=weighted_choice(nodes,[(len(adj[x])+1)**1.5 for x in nodes],rng)
            candidates=[v for v in nodes if v!=u and len(adj[u])<CAP
                        and len(adj[v])<CAP and v not in adj[u]]
            if candidates:
                v=weighted_choice(candidates,[(len(adj[x])+1)**1.5 for x in candidates],rng)
                add(u,v)
    else:
        raise ValueError(kind)
    assert sum(map(len,adj))//2==M
    assert max(map(len,adj))<=CAP
    return adj

def move(adj, alpha, rng):
    degree=[len(x) for x in adj]
    donors=[u for u in range(N) if degree[u]>0]
    u=weighted_choice(donors,[(degree[u]+1)**alpha for u in donors],rng)
    v=rng.choice(tuple(adj[u]))
    receivers=[w for w in range(N) if w not in (u,v) and degree[w]<CAP and v not in adj[w]]
    if not receivers: return False
    w=weighted_choice(receivers,[(CAP-degree[w])**alpha for w in receivers],rng)
    adj[u].remove(v); adj[v].remove(u)
    adj[w].add(v); adj[v].add(w)
    return True

def evolve(adj, alpha, count, rng):
    done=tries=0
    while done<count and tries<count*50:
        tries+=1
        done+=int(move(adj,alpha,rng))
    return done

def graph_from_adj(adj):
    g=nx.Graph(); g.add_nodes_from(range(N))
    for u in range(N):
        for v in adj[u]:
            if u<v: g.add_edge(u,v)
    return g

def measure(adj):
    g=graph_from_adj(adj)
    degrees=[len(x) for x in adj]
    hist=[degrees.count(k) for k in range(CAP+1)]
    component_sizes=sorted([len(c) for c in nx.connected_components(g)],reverse=True)
    assort=nx.degree_assortativity_coefficient(g)
    if not math.isfinite(assort): assort=float("nan")
    lap=nx.laplacian_matrix(g,nodelist=range(N)).toarray().astype(float)
    eigenvalues=np.linalg.eigvalsh(lap)
    lambda2=max(0.0,float(eigenvalues[1]))
    communities=list(nx.community.greedy_modularity_communities(g))
    modularity=nx.community.modularity(g,communities) if len(communities)>1 else 0.0
    return {
        "gini":gini(degrees),"degree_hist":str(hist),
        "component_sizes":str(component_sizes),
        "component_count":len(component_sizes),
        "largest_component":component_sizes[0],
        "isolated":hist[0],"assortativity":assort,
        "lambda2":lambda2,"modularity":modularity,
        "max_degree":max(degrees),"edges":g.number_of_edges()
    }

def main():
    rows=[]
    for kind in KINDS:
        for alpha in ALPHAS:
            for seed in range(SEEDS):
                adj=initial_adjacency(51000+seed*17+len(kind)*101,kind)
                rng=random.Random(52000+seed*1009+int(alpha*10)+len(kind)*13)
                done=0
                for checkpoint in CHECKPOINTS:
                    target=checkpoint-done
                    if target:
                        done+=evolve(adj,alpha,target,rng)
                    rows.append({"kind":kind,"alpha":alpha,"seed":seed,
                                 "steps":done,**measure(adj)})
                    if done<checkpoint: break
    data=pd.DataFrame(rows)
    summary=data.groupby(["kind","alpha","steps"]).agg(
        runs=("seed","count"),gini=("gini","mean"),
        isolated=("isolated","mean"),components=("component_count","mean"),
        largest_component=("largest_component","mean"),
        assortativity=("assortativity","mean"),lambda2=("lambda2","mean"),
        modularity=("modularity","mean"),max_degree=("max_degree","max")
    )
    print(summary.round(4))
    assert len(data)==len(KINDS)*len(ALPHAS)*SEEDS*len(CHECKPOINTS)
    assert (data.steps==data.steps.max()).groupby(
        [data.kind,data.alpha,data.seed]).max().all()
    assert (data.edges==M).all()
    assert (data.max_degree<=CAP).all()
    print("PASS:",len(data),"checkpoints; 120 trajectories; 2.4 million successful rewires.")

if __name__=="__main__":
    main()

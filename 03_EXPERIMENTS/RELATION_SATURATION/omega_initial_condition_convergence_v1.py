"""Ω initial-condition convergence experiment.

Three initial graph families; identical constraints and feedback dynamics.
N=60, degree cap=4, M=96 edges, alpha=2, 3000 successful transfers.
"""
from __future__ import annotations
import random
from statistics import mean, pstdev


def gini(values):
    x=sorted(values); n=len(x); total=sum(x)
    return 0.0 if total==0 else 2*sum((i+1)*v for i,v in enumerate(x))/(n*total)-(n+1)/n


def build_graph(kind, seed, n=60, cap=4, m=96):
    rng=random.Random(seed + {"balanced":0,"centralized":100000,"fragmented":200000}[kind])
    edges=set(); adj=[set() for _ in range(n)]; degree=[0]*n

    def add(u,v):
        if u==v or v in adj[u] or degree[u]>=cap or degree[v]>=cap:
            return False
        edges.add((min(u,v),max(u,v)))
        adj[u].add(v); adj[v].add(u); degree[u]+=1; degree[v]+=1
        return True

    if kind=="fragmented":
        groups=[list(range(0,20)),list(range(20,40)),list(range(40,60))]
        for group in groups:
            pairs=[(u,v) for i,u in enumerate(group) for v in group[i+1:]]
            rng.shuffle(pairs)
            before=len(edges)
            for u,v in pairs:
                if len(edges)-before==32: break
                add(u,v)
            if len(edges)-before!=32:
                raise RuntimeError("Could not build fragmented block")
        return edges

    if kind=="balanced":
        pairs=[(u,v) for u in range(n) for v in range(u+1,n)]
        rng.shuffle(pairs)
        for u,v in pairs:
            if len(edges)==m: break
            add(u,v)
    elif kind=="centralized":
        def pick(items, weights):
            r=rng.random()*sum(weights); acc=0
            for x,w in zip(items,weights):
                acc+=w
                if acc>=r: return x
            return items[-1]
        attempts=0
        while len(edges)<m and attempts<500000:
            attempts+=1
            available=[u for u in range(n) if degree[u]<cap]
            u=pick(available,[(degree[x]+1)**2 for x in available])
            candidates=[v for v in available if v!=u and v not in adj[u]]
            if not candidates: continue
            v=pick(candidates,[(degree[x]+1)**2 for x in candidates])
            add(u,v)
    else:
        raise ValueError(kind)

    if len(edges)!=m:
        raise RuntimeError(f"Could not build {kind} graph: {len(edges)} edges")
    return edges


def weighted_pick(items, weights, rng):
    r=rng.random()*sum(weights); acc=0
    for item,w in zip(items,weights):
        acc+=w
        if acc>=r: return item
    return items[-1]


def metrics(n, edges):
    adj=[set() for _ in range(n)]; degree=[0]*n
    for u,v in edges:
        adj[u].add(v); adj[v].add(u); degree[u]+=1; degree[v]+=1
    seen=set(); components=0
    for s in range(n):
        if s not in seen:
            components+=1; seen.add(s); stack=[s]
            while stack:
                u=stack.pop()
                for v in adj[u]:
                    if v not in seen:
                        seen.add(v); stack.append(v)
    return {
        "edges":len(edges), "gini":gini(degree), "degree_sd":pstdev(degree),
        "isolated":sum(d==0 for d in degree), "components":components,
        "min_degree":min(degree), "max_degree":max(degree),
        "cap_ok":max(degree)<=4,
    }


def evolve(initial_edges, seed, n=60, cap=4, alpha=2, moves=3000):
    edges=set(initial_edges); adj=[set() for _ in range(n)]; degree=[0]*n
    for u,v in edges:
        adj[u].add(v); adj[v].add(u); degree[u]+=1; degree[v]+=1
    rng=random.Random(seed*1000003+987654)
    done=0; attempts=0
    while done<moves and attempts<moves*100:
        attempts+=1
        donors=[u for u in range(n) if degree[u]>0]
        receivers=[w for w in range(n) if degree[w]<cap]
        if not donors or not receivers: break
        u=weighted_pick(donors,[(degree[x]+1)**alpha for x in donors],rng)
        w=weighted_pick(receivers,[(cap-degree[x])**alpha for x in receivers],rng)
        if u==w: continue
        neighbors=list(adj[u]); rng.shuffle(neighbors)
        for v in neighbors:
            if v==w or v in adj[w]: continue
            old=(min(u,v),max(u,v)); new=(min(w,v),max(w,v))
            if new in edges: continue
            edges.remove(old); edges.add(new)
            adj[u].remove(v); adj[v].remove(u)
            adj[w].add(v); adj[v].add(w)
            degree[u]-=1; degree[w]+=1
            done+=1
            break
    if done!=moves:
        raise RuntimeError(f"Only completed {done}/{moves} moves")
    return edges,done


def main():
    for kind in ("balanced","centralized","fragmented"):
        rows=[]
        for seed in range(50):
            initial=build_graph(kind,seed)
            before=metrics(60,initial)
            final,done=evolve(initial,seed)
            after=metrics(60,final)
            assert len(final)==96 and after["cap_ok"] and done==3000
            rows.append((before,after))
        print(kind)
        for label,idx in (("before",0),("after",1)):
            print(label,{
                key:mean(row[idx][key] for row in rows)
                for key in ("gini","isolated","components","edges")
            })
        print("single_component_after",sum(row[1]["components"]==1 for row in rows),"/50")


if __name__=="__main__":
    main()

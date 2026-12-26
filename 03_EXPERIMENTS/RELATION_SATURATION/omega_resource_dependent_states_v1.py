#!/usr/bin/env python3
"""Reproduction harness for Ω Experiment 15."""
import random
import statistics
import networkx as nx
import pandas as pd

N, CAP, ALPHA, STEPS = 60, 4, 2.0, 3000
LEVELS = [48, 72, 96, 108]

def gini(values):
    x = sorted(values)
    n, s = len(x), sum(x)
    return 0.0 if s == 0 else sum((2*i-n-1)*v for i, v in enumerate(x, 1))/(n*s)

def weighted_choice(items, weights, rng):
    total = sum(weights)
    if total <= 0:
        return rng.choice(items)
    point, acc = rng.random()*total, 0.0
    for item, weight in zip(items, weights):
        acc += weight
        if point <= acc:
            return item
    return items[-1]

def build(seed, m):
    rng = random.Random(seed)
    g = nx.Graph()
    g.add_nodes_from(range(N))
    pairs = [(u,v) for u in range(N) for v in range(u+1,N)]
    rng.shuffle(pairs)
    for u,v in pairs:
        if g.number_of_edges() >= m:
            break
        if g.degree(u) < CAP and g.degree(v) < CAP:
            g.add_edge(u,v)
    assert g.number_of_edges() == m
    return g

def step(g, alpha, rng):
    d = dict(g.degree())
    donors = [u for u in range(N) if d[u] > 0]
    if not donors:
        return False
    u = weighted_choice(donors, [(d[u]+1)**alpha for u in donors], rng)
    neighbors = list(g.neighbors(u))
    if not neighbors:
        return False
    v = rng.choice(neighbors)
    receivers = [w for w in range(N)
                 if w not in (u,v) and d[w] < CAP and not g.has_edge(w,v)]
    if not receivers:
        return False
    w = weighted_choice(receivers, [(CAP-d[w])**alpha for w in receivers], rng)
    g.remove_edge(u,v)
    g.add_edge(w,v)
    return True

def evolve(g, alpha, rng):
    success = attempts = 0
    while success < STEPS and attempts < STEPS*50:
        attempts += 1
        success += int(step(g, alpha, rng))
    return success

def resize(g, target, rng):
    if target < g.number_of_edges():
        edges = list(g.edges())
        rng.shuffle(edges)
        for edge in edges[:g.number_of_edges()-target]:
            g.remove_edge(*edge)
    else:
        pairs = [(u,v) for u in range(N) for v in range(u+1,N) if not g.has_edge(u,v)]
        rng.shuffle(pairs)
        for u,v in pairs:
            if g.number_of_edges() >= target:
                break
            if g.degree(u) < CAP and g.degree(v) < CAP:
                g.add_edge(u,v)
    return g.number_of_edges()

def initial_graph(seed, m, kind):
    rng = random.Random(seed)
    g = nx.Graph()
    g.add_nodes_from(range(N))
    if kind == "fragmented":
        groups = [list(range(0,20)), list(range(20,40)), list(range(40,60))]
        targets = [m//3]*3
        for i in range(m % 3):
            targets[i] += 1
        for group, target in zip(groups, targets):
            pairs = [(u,v) for i,u in enumerate(group) for v in group[i+1:]]
            rng.shuffle(pairs)
            count = 0
            for u,v in pairs:
                if count >= target:
                    break
                if g.degree(u) < CAP and g.degree(v) < CAP:
                    g.add_edge(u,v)
                    count += 1
    elif kind == "balanced":
        pairs = [(u,v) for u in range(N) for v in range(u+1,N)]
        rng.shuffle(pairs)
        for u,v in pairs:
            if g.number_of_edges() >= m:
                break
            if g.degree(u) < CAP and g.degree(v) < CAP:
                g.add_edge(u,v)
    elif kind == "centralized":
        tries = 0
        while g.number_of_edges() < m and tries < 200000:
            tries += 1
            nodes = list(range(N))
            u = weighted_choice(nodes, [(g.degree(x)+1)**1.5 for x in nodes], rng)
            candidates = [v for v in nodes if v != u and g.degree(u) < CAP
                          and g.degree(v) < CAP and not g.has_edge(u,v)]
            if candidates:
                v = weighted_choice(candidates, [(g.degree(x)+1)**1.5 for x in candidates], rng)
                g.add_edge(u,v)
    else:
        raise ValueError(kind)
    if g.number_of_edges() < m:
        pairs = [(u,v) for u in range(N) for v in range(u+1,N) if not g.has_edge(u,v)]
        rng.shuffle(pairs)
        for u,v in pairs:
            if g.number_of_edges() >= m:
                break
            if g.degree(u) < CAP and g.degree(v) < CAP:
                g.add_edge(u,v)
    assert g.number_of_edges() == m, (kind,m,g.number_of_edges())
    return g

def measure(g):
    degrees = [g.degree(i) for i in range(N)]
    return {
        "edges": g.number_of_edges(),
        "gini": gini(degrees),
        "isolated": sum(x == 0 for x in degrees),
        "components": nx.number_connected_components(g),
        "degree_sd": statistics.pstdev(degrees),
        "max_degree": max(degrees),
    }

def main():
    independent = []
    for m in LEVELS:
        for seed in range(50):
            g = build(11000+seed, m)
            before = measure(g)
            done = evolve(g, ALPHA, random.Random(12000+seed*31+m))
            after = measure(g)
            independent.append({"M":m,"seed":seed,"initial_gini":before["gini"],
                                "completed":done,**after})
    ind = pd.DataFrame(independent)
    print("\nINDEPENDENT RESOURCE LEVELS")
    print(ind.groupby("M").agg(
        runs=("seed","count"), initial_gini=("initial_gini","mean"),
        final_gini=("gini","mean"), isolated=("isolated","mean"),
        components=("components","mean"),
        one_component_pct=("components",lambda s:100*(s==1).mean())).round(4))

    path = [48,72,96,108,96,72,48]
    transition = []
    for seed in range(50):
        g = build(21000+seed, path[0])
        for stage,target in enumerate(path):
            resize(g,target,random.Random(22000+seed*101+stage))
            pre = measure(g)
            done = evolve(g,ALPHA,random.Random(23000+seed*1009+stage*17+target))
            post = measure(g)
            transition.append({"seed":seed,"stage":stage,"M":target,
                               "pre_gini":pre["gini"],"completed":done,**post})
    tr = pd.DataFrame(transition)
    print("\nRESOURCE PATH")
    print(tr.groupby(["stage","M"]).agg(
        runs=("seed","count"),pre_gini=("pre_gini","mean"),
        post_gini=("gini","mean"),components=("components","mean"),
        one_component_pct=("components",lambda s:100*(s==1).mean())).round(4))

    initial = []
    for m in LEVELS:
        for kind in ["balanced","centralized","fragmented"]:
            for seed in range(30):
                g = initial_graph(30000+seed*13+m,m,kind)
                before = measure(g)
                done = evolve(g,ALPHA,random.Random(40000+seed*101+m*3+len(kind)))
                after = measure(g)
                initial.append({"M":m,"kind":kind,"seed":seed,
                                "initial_gini":before["gini"],
                                "initial_components":before["components"],
                                "completed":done,**after})
    ic = pd.DataFrame(initial)
    print("\nINITIAL STRUCTURES")
    print(ic.groupby(["M","kind"]).agg(
        runs=("seed","count"),initial_gini=("initial_gini","mean"),
        final_gini=("gini","mean"),components=("components","mean"),
        isolated=("isolated","mean"),
        one_component_pct=("components",lambda s:100*(s==1).mean())).round(4))

    assert len(ind)+len(tr)+len(ic) == 910
    assert (ind.completed == STEPS).all()
    assert (tr.completed == STEPS).all()
    assert (ic.completed == STEPS).all()
    assert (ind.edges == ind.M).all()
    assert (tr.edges == tr.M).all()
    assert (ic.edges == ic.M).all()
    assert (ind.max_degree <= CAP).all()
    assert (tr.max_degree <= CAP).all()
    assert (ic.max_degree <= CAP).all()
    print("\nPASS: 910 runs; successful-step counts, edge totals and degree caps verified.")

if __name__ == "__main__":
    main()

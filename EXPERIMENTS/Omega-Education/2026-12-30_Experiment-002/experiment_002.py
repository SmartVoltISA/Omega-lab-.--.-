#!/usr/bin/env python3
"""Ω-Education Experiment 002: compositional rule induction from primitive operators."""
import argparse, itertools, random, json, statistics
from pathlib import Path
N_VARS=4
XS=list(range(1<<N_VARS))
OPS=("AND","OR","XOR")
FULL=(1<<len(XS))-1
def var_tt(j,neg=False):
    v=0
    for x in XS:
        if (((x>>j)&1)^int(neg)): v|=1<<x
    return v
def apply(op,a,b=None):
    if op=="AND": return a&b
    if op=="OR": return a|b
    if op=="XOR": return a^b
    if op=="NOT": return FULL^a
    raise ValueError(op)
def build_grammar():
    best={}
    for j in range(N_VARS):
        for neg in (False,True):
            t=var_tt(j,neg); best[t]=(0,("NOT " if neg else "")+f"x{j}")
    base=list(best.items())
    for (ta,(ca,ea)),(tb,(cb,eb)) in itertools.product(base,repeat=2):
        for op in OPS:
            t=apply(op,ta,tb); cost=ca+cb+1
            if t not in best or cost<best[t][0]: best[t]=(cost,f"({ea} {op} {eb})")
    layer1=list(best.items())
    for (ta,(ca,ea)),(tb,(cb,eb)) in itertools.product(layer1,base):
        for op in OPS:
            t=apply(op,ta,tb); cost=ca+cb+1
            if t not in best or cost<best[t][0]: best[t]=(cost,f"({ea} {op} {eb})")
    return [(t,c,e) for t,(c,e) in best.items()]
def bit(t,x): return (t>>x)&1
def target_rule(r):
    a,b,c=[var_tt(r.randrange(N_VARS),bool(r.randrange(2))) for _ in range(3)]
    return apply(r.choice(OPS),apply(r.choice(OPS),a,b),c)
def nearest_neighbor(train,x):
    ds=[((x^xx).bit_count(),y) for xx,y in train]
    d=min(z[0] for z in ds); ys=[y for dd,y in ds if dd==d]
    return int(sum(ys)*2>=len(ys))
def run_one(seed,candidates,train_n=8,noise=0.,random_target=False):
    r=random.Random(seed); target=r.getrandbits(16) if random_target else target_rule(r)
    train_x=set(r.sample(XS,train_n)); train=[]
    for x in sorted(train_x):
        y=bit(target,x)
        if r.random()<noise: y=1-y
        train.append((x,y))
    test=[x for x in XS if x not in train_x]
    scored=[]
    for t,cost,expr in candidates:
        err=sum(bit(t,x)!=y for x,y in train)
        scored.append((err,cost,t,expr))
    err,cost,chosen,expr=min(scored,key=lambda z:(z[0],z[1],z[2]))
    omega=sum(bit(chosen,x)==bit(target,x) for x in test)/len(test)
    majority=int(sum(y for _,y in train)*2>=len(train))
    maj=sum(majority==bit(target,x) for x in test)/len(test)
    knn=sum(nearest_neighbor(train,x)==bit(target,x) for x in test)/len(test)
    return dict(omega=omega,majority=maj,knn=knn,train_errors=err,
                chosen_complexity=cost,target=target,chosen=chosen,expression=expr)
def summarize(rows):
    out={}
    for key in ("omega","majority","knn","train_errors","chosen_complexity"):
        vals=[r[key] for r in rows]; m=statistics.mean(vals); sd=statistics.stdev(vals)
        out[key]={"mean":m,"sd":sd,"ci95_normal":[m-1.96*sd/(len(vals)**.5),m+1.96*sd/(len(vals)**.5)]}
    return out
def main():
    p=argparse.ArgumentParser(); p.add_argument("--trials",type=int,default=2000)
    p.add_argument("--seed",type=int,default=20261230); p.add_argument("--out",default="results.json")
    a=p.parse_args(); candidates=build_grammar(); results={}
    for n in (4,8,12):
        for noise in (0.,.1):
            structured=[run_one(a.seed+100000*n+i,candidates,n,noise,False) for i in range(a.trials)]
            results[f"structured_train{n}_noise{noise}"]=summarize(structured)
            if noise==0:
                control=[run_one(a.seed+200000*n+i,candidates,n,0.,True) for i in range(a.trials)]
                results[f"random_control_train{n}"]=summarize(control)
    payload={"experiment":"Omega-Education-002","trials_per_condition":a.trials,
             "candidate_functions":len(candidates),"max_binary_ops":2,"results":results}
    Path(a.out).write_text(json.dumps(payload,indent=2),encoding="utf-8")
    print(json.dumps(payload,indent=2))
if __name__=="__main__": main()

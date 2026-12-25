"""Ω-INFO-07: topology vs degree-sequence contribution to recovery.
Python 3; dependencies: numpy, pandas, scipy.
Run: python omega_info_07.py
Writes omega_info_07_results.csv and omega_info_07_summary.csv.
"""
import numpy as np
import pandas as pd
from math import pi
from scipy.stats import sem, ttest_rel, t

N, P, K, F, DT, STEPS, NREP = 24, .26, .45, .06, .04, 500, 24

def make_graph(rng):
    u=np.triu((rng.random((N,N))<P).astype(float),1)
    return u+u.T

def damage(a,rng,f=.40):
    b=a.copy(); e=np.array(np.where(np.triu(b,1))).T
    m=max(1,round(len(e)*f))
    for z in rng.choice(len(e),m,replace=False):
        i,j=e[z]; b[i,j]=b[j,i]=0
    return b

def degree_preserving_rewire(a,rng,factor=12):
    b=a.copy(); attempts=max(1,int((b.sum()/2)*factor))
    for _ in range(attempts):
        e=np.array(np.where(np.triu(b,1))).T
        if len(e)<2: break
        (u,v),(x,y)=e[rng.choice(len(e),2,replace=False)]
        if len({u,v,x,y})<4: continue
        if rng.random()<.5: edges=((u,x),(v,y))
        else: edges=((u,y),(v,x))
        (a1,b1),(a2,b2)=edges
        if b[a1,b1] or b[a2,b2]: continue
        b[u,v]=b[v,u]=b[x,y]=b[y,x]=0
        b[a1,b1]=b[b1,a1]=b[a2,b2]=b[b2,a2]=1
    return b

def er_same_edges(a,rng):
    pairs=[(i,j) for i in range(N) for j in range(i+1,N)]
    m=int(a.sum()/2); b=np.zeros_like(a)
    for ix in rng.choice(len(pairs),m,replace=False):
        i,j=pairs[ix]; b[i,j]=b[j,i]=1
    return b

def partial_recovery(a,d,rng,fraction=.5):
    out=d.copy(); missing=np.array(np.where(np.triu(a-d,1))).T
    n=max(1,int(round(len(missing)*fraction)))
    for i,j in missing[rng.choice(len(missing),n,replace=False)]:
        out[i,j]=out[j,i]=1
    target=int(a.sum()/2); current=int(out.sum()/2)
    candidates=[(i,j) for i in range(N) for j in range(i+1,N) if out[i,j]==0]
    for ix in rng.choice(len(candidates),target-current,replace=False):
        i,j=candidates[ix]; out[i,j]=out[j,i]=1
    return out

def integrate(theta,a,omega,t0):
    deg=np.maximum(a.sum(1),1); recent=[]
    def deriv(th,tt):
        diff=th[None,:]-th[:,None]
        coupling=K*(a*np.sin(diff)).sum(1)/deg
        return omega+coupling+F*np.sin(tt-th)
    for s in range(STEPS):
        tt=t0+s*DT
        k1=deriv(theta,tt); k2=deriv(theta+DT*k1/2,tt+DT/2)
        k3=deriv(theta+DT*k2/2,tt+DT/2); k4=deriv(theta+DT*k3,tt+DT)
        theta=theta+DT*(k1+2*k2+2*k3+k4)/6
        if s>=STEPS-100: recent.append(abs(np.mean(np.exp(1j*theta))))
    return theta,float(np.mean(recent))

def phase_similarity(x,y):
    dx=x-x.mean(); dy=y-y.mean()
    return float(abs(np.mean(np.exp(1j*(dx-dy)))))

def main():
    rows=[]
    for seed in range(NREP):
        rng=np.random.default_rng(12000+seed)
        original=make_graph(rng)
        omega=rng.normal(1,.2,N); theta=rng.uniform(-pi,pi,N)
        base_theta,base_r=integrate(theta.copy(),original,omega,0)
        damaged=damage(original,rng)
        damaged_theta,damaged_r=integrate(base_theta.copy(),damaged,omega,STEPS*DT)
        conditions={
            "original":original,
            "degree_preserving":degree_preserving_rewire(original,rng),
            "ER_same_edges":er_same_edges(original,rng),
            "partial_original_50pct":partial_recovery(original,damaged,rng,.5)
        }
        for name,g in conditions.items():
            th,r=integrate(damaged_theta.copy(),g,omega,2*STEPS*DT)
            rows.append(dict(seed=seed,condition=name,edges=int(g.sum()/2),R=r,
                state_similarity=phase_similarity(th,base_theta),
                degree_std=float(np.std(g.sum(1))),
                degree_correlation_original=float(np.corrcoef(original.sum(1),g.sum(1))[0,1])))
    raw=pd.DataFrame(rows); raw.to_csv("omega_info_07_results.csv",index=False)
    wide=raw.pivot(index="seed",columns="condition",values="R")
    wide_s=raw.pivot(index="seed",columns="condition",values="state_similarity")
    summary=raw.groupby("condition").agg(R_mean=("R","mean"),R_sem=("R",sem),
      state_similarity_mean=("state_similarity","mean"),state_similarity_sem=("state_similarity",sem),
      mean_edges=("edges","mean"),degree_std_mean=("degree_std","mean"),
      degree_corr_mean=("degree_correlation_original","mean")).reset_index()
    summary.to_csv("omega_info_07_summary.csv",index=False)
    for x,y in [("original","degree_preserving"),("original","ER_same_edges"),
                ("original","partial_original_50pct"),("degree_preserving","ER_same_edges")]:
        print(x,"vs",y,"R paired",ttest_rel(wide[x],wide[y]))
        print("state paired",ttest_rel(wide_s[x],wide_s[y]))
    print(summary.to_string(index=False))
    print(raw.to_string(index=False))

if __name__=="__main__": main()

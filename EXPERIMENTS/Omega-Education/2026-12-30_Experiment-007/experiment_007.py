import numpy as np, pandas as pd
from sklearn.metrics import accuracy_score
SEEDS=6; KTRUE=12; KC=range(4,17)

def spec(rng, nonbimodal=False):
    return {'sign':rng.choice([-1.,1.],18),'scale':rng.uniform(.7,1.5,18),'offset':rng.uniform(-1.5,1.5,18),'perm':rng.permutation(18),'nonbimodal':nonbimodal}
def sample(rng,n,sp,rule=.60,noise=0):
    z=(rng.random((n,KTRUE))<.5).astype(float)
    if sp['nonbimodal']: rel=rng.normal(0,1,(n,KTRUE))+(z-.5)*.65
    else: rel=z+rng.normal(0,.20,(n,KTRUE))
    x=np.c_[rel,rng.normal(0,1,(n,6))]
    x=(x*sp['sign']*sp['scale']+sp['offset'])[:,sp['perm']]
    y=(z.mean(1)>=rule).astype(int)
    if noise: flip=rng.random(n)<noise; y[flip]=1-y[flip]
    return x,y

def scores(x):
    out=[]; qs=np.linspace(.15,.85,9)
    for j in range(x.shape[1]):
        v=x[:,j]; total=np.var(v)*len(v)+1e-12; best=0
        for q in qs:
            cut=np.quantile(v,q); a=v[v<=cut]; b=v[v>cut]
            if len(a)>4 and len(b)>4:
                s=((a-a.mean())**2).sum()+((b-b.mean())**2).sum()
                best=max(best,1-s/total)
        out.append(best)
    return np.array(out)
def orient(raw,y):
    signs=[]
    for j in range(raw.shape[1]):
        c=np.corrcoef(raw[:,j],y)[0,1]
        signs.append(1 if not np.isfinite(c) or c>=0 else -1)
    return np.array(signs)
def fit_source(x,y):
    sc=scores(x); best=(-1,None,None)
    rng=np.random.default_rng(12345); ix=rng.permutation(len(y)); tr=ix[:int(.65*len(y))]; va=ix[int(.65*len(y)):]
    for k in KC:
        idx=np.argsort(sc)[-k:]; med=np.median(x[tr][:,idx],axis=0)
        raw=(x[tr][:,idx]>med).astype(float); sg=orient(raw,y[tr])
        def fr(xx):
            r=(xx[:,idx]>med).astype(float); return np.where(sg[None,:]>0,r,1-r).mean(1)
        fva=fr(x[va]); ths=np.linspace(.15,.85,29)
        vals=[accuracy_score(y[va],fva>=t) for t in ths]
        ixbest=int(np.argmax(vals)); score=vals[ixbest]-.001*(k-12)**2
        if score>best[0]: best=(score,k,ths[ixbest])
    return best[1],best[2]
def transfer(xu,xc,yc,xt,k,t):
    idx=np.argsort(scores(xu))[-k:]; med=np.median(xu[:,idx],axis=0)
    rc=(xc[:,idx]>med).astype(float); sg=orient(rc,yc)
    rt=(xt[:,idx]>med).astype(float); ft=np.where(sg[None,:]>0,rt,1-rt).mean(1)
    return (ft>=t).astype(int),ft
def one(seed,mode,noise):
    rng=np.random.default_rng(seed); ss=spec(rng); sx,sy=sample(rng,360,ss,noise=noise)
    k,t=fit_source(sx,sy); ts=spec(rng,nonbimodal=(mode=='target_nonbimodal'))
    rule={'shared':.60,'changed_signal':.35,'changed_graph':.80,'target_nonbimodal':.60}[mode]
    xu,_=sample(rng,300,ts,rule); xc,yc=sample(rng,24,ts,rule); xt,yt=sample(rng,600,ts,rule)
    p,_=transfer(xu,xc,yc,xt,k,t); acc=accuracy_score(yt,p)
    idx=np.argsort(scores(xu))[-k:]; med=np.median(xu[:,idx],axis=0); sg=orient((xc[:,idx]>med).astype(float),yc)
    def frac(xx):
        r=(xx[:,idx]>med).astype(float); return np.where(sg[None,:]>0,r,1-r).mean(1)
    fc,fx=frac(xc),frac(xt); ths=np.linspace(.15,.85,29)
    local_t=max(ths,key=lambda q:accuracy_score(yc,fc>=q)); local=accuracy_score(yt,fx>=local_t)
    maj=max(yt.mean(),1-yt.mean())
    null_y=rng.permutation(sy); sc=scores(sx); ni=np.argsort(sc)[-k:]; nm=np.median(sx[:,ni],axis=0)
    nr=(sx[:,ni]>nm).astype(float); ns=orient(nr,null_y); nf=np.where(ns[None,:]>0,nr,1-nr).mean(1)
    nt=max(np.linspace(.15,.85,29),key=lambda q:accuracy_score(null_y,nf>=q))
    npred,_=transfer(xu,xc,yc,xt,k,nt)
    return dict(seed=seed,mode=mode,source_noise=noise,selected_k=k,transfer_accuracy=acc,target_local_accuracy=local,majority_accuracy=maj,random_label_transfer_accuracy=accuracy_score(yt,npred))

if __name__=='__main__':
    rows=[]
    for mode in ['shared','changed_signal','changed_graph','target_nonbimodal']:
        for noise in ([0,.05,.10] if mode=='shared' else [.05]):
            for s in range(SEEDS): rows.append(one(70000+s,mode,noise))
    df=pd.DataFrame(rows); df.to_csv('raw_trials.csv',index=False)
    summary=df.groupby(['mode','source_noise']).agg({c:['mean','std'] for c in ['selected_k','transfer_accuracy','target_local_accuracy','majority_accuracy','random_label_transfer_accuracy']}).round(5)
    summary.to_csv('summary.csv')
    print(summary.to_string())

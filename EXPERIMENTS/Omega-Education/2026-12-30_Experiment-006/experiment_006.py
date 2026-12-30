import numpy as np, pandas as pd, json
from pathlib import Path

def gen_domain(domain,n,threshold=.60,label_noise=0.,rng=None):
    rng = rng or np.random.default_rng()
    z=rng.integers(0,2,size=(n,12))
    if domain=="circuit":
        sig=z*1.5 + rng.normal(0,.22,(n,12))
        nuis=rng.normal(.6,.45,(n,6))
        x=np.concatenate([sig,nuis],axis=1)
    elif domain=="signal":
        sig=.25 + z*1.0 + rng.normal(0,.18,(n,12))
        nuis=rng.normal(.1,.35,(n,6))
        x=np.concatenate([sig,nuis],axis=1)[:,rng.permutation(18)]
    elif domain=="graph":
        sig=-.35 + z*2.1 + rng.normal(0,.28,(n,12))
        nuis=rng.normal(1.1,.55,(n,6))
        x=np.concatenate([sig,nuis],axis=1)[:,rng.permutation(18)]
    else: raise ValueError(domain)
    y=(z.mean(axis=1)>=threshold).astype(int)
    if label_noise:
        flip=rng.random(n)<label_noise
        y=np.where(flip,1-y,y)
    return x,y

def feature_scores(x):
    scores=[]
    for j in range(x.shape[1]):
        a=np.sort(x[:,j]); n=len(a)
        cs=np.cumsum(a); cs2=np.cumsum(a*a)
        k=np.arange(max(2,int(.05*n)), min(n-2,int(.95*n))+1)
        sse1=cs2[k-1]-cs[k-1]**2/k
        nr=n-k
        sse2=(cs2[-1]-cs2[k-1])-(cs[-1]-cs[k-1])**2/nr
        total_sse=cs2[-1]-cs[-1]**2/n
        improvement=(total_sse-(sse1+sse2))/max(total_sse,1e-9)
        scores.append(float(np.max(improvement)))
    return np.array(scores)

def active_features(x, selected):
    out=[]
    for j in selected:
        a=x[:,j]; s=np.sort(a); n=len(s)
        cs=np.cumsum(s); cs2=np.cumsum(s*s)
        k=np.arange(max(2,int(.05*n)), min(n-2,int(.95*n))+1)
        nr=n-k
        sse1=cs2[k-1]-cs[k-1]**2/k
        sse2=(cs2[-1]-cs2[k-1])-(cs[-1]-cs[k-1])**2/nr
        ix=np.argmin(sse1+sse2)
        cut=(s[k[ix]-1]+s[k[ix]])/2
        out.append(a>cut)
    return np.array(out).T.astype(float)

def infer_threshold(x,y):
    selected=np.argsort(feature_scores(x))[-12:]
    frac=active_features(x,selected).mean(axis=1)
    candidates=np.linspace(.25,.95,141)
    scores=np.array([np.mean((frac>=t)==y) for t in candidates])
    best=np.flatnonzero(scores==scores.max())
    ix=min(best,key=lambda i:abs(candidates[i]-.6))
    return float(candidates[ix])

def run_trial(seed,target,noise,target_threshold=.60):
    rng=np.random.default_rng(seed)
    sx,sy=gen_domain("circuit",300,threshold=.60,label_noise=noise,rng=rng)
    ux,_=gen_domain(target,300,threshold=target_threshold,rng=rng)
    lx,ly=gen_domain(target,8,threshold=target_threshold,label_noise=noise,rng=rng)
    tx,ty=gen_domain(target,500,threshold=target_threshold,rng=rng)
    source_t=infer_threshold(sx,sy)
    target_selected=np.argsort(feature_scores(ux))[-12:]
    target_frac=active_features(tx,target_selected).mean(axis=1)
    transfer=(target_frac>=source_t).astype(int)
    local_train_frac=active_features(lx,target_selected).mean(axis=1)
    candidates=np.linspace(.25,.95,141)
    scores=np.array([np.mean((local_train_frac>=t)==ly) for t in candidates])
    best=np.flatnonzero(scores==scores.max())
    ix=min(best,key=lambda i:abs(candidates[i]-.6))
    local=(target_frac>=candidates[ix]).astype(int)
    majority=np.full(len(ty),int(np.mean(ly)>=.5))
    return np.mean(transfer==ty),np.mean(local==ty),np.mean(majority==ty),source_t

def main():
    rows=[]
    for target in ["signal","graph"]:
        for noise in [0.,.05,.10]:
            for i in range(120):
                vals=run_trial(900000+int(noise*1000)*10000+i,target,noise)
                rows.append({"target":target,"noise":noise,"seed":i,"transfer":vals[0],"local":vals[1],"majority":vals[2],"source_threshold":vals[3],"rule":"shared"})
        changed=.35 if target=="signal" else .80
        for i in range(120):
            vals=run_trial(990000+int(changed*1000)*1000+i,target,.05,changed)
            rows.append({"target":target,"noise":.05,"seed":i,"transfer":vals[0],"local":vals[1],"majority":vals[2],"source_threshold":vals[3],"rule":"changed"})
    df=pd.DataFrame(rows)
    out=Path(__file__).resolve().parent
    df.to_csv(out/"raw_trials.csv",index=False)
    summary=[]
    for (target,noise,rule),g in df.groupby(["target","noise","rule"]):
        summary.append({"target":target,"noise":float(noise),"rule":rule,"n":int(len(g)),
            "transfer_mean":float(g.transfer.mean()),"local_mean":float(g.local.mean()),
            "majority_mean":float(g.majority.mean()),"transfer_sd":float(g.transfer.std(ddof=1)),
            "local_sd":float(g.local.std(ddof=1))})
    (out/"summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    print(json.dumps(summary,indent=2))
if __name__=="__main__": main()

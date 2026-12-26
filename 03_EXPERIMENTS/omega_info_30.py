import numpy as np, pandas as pd, argparse
from pathlib import Path
from scipy.stats import ttest_rel
def task(r,c,n,noise):
 x=r.normal(size=(n,8))
 W=np.array([[1,.5,-.7,.2,0,.4,-.3,.6],[-.5,1,.3,-.8,.6,0,.4,-.2],[.4,-.6,1.1,.3,-.5,.7,0,.2],[.7,.2,-.4,1,.3,-.6,.8,-.5]])
 b=np.array([.15,-.10,.20,-.05]); y=x@W[c]+b[c]+r.normal(0,noise,n)
 oh=np.zeros((n,4)); oh[:,c]=1
 return np.c_[x,oh],y
def mse(w,X,y): return np.mean((X@w-y)**2)
def update(w,X,y,lr):
 e=X@w-y
 return w-lr*(2/len(y))*(X.T@e)
def stream(seed,noise):
 r=np.random.default_rng(seed); phases=[("A",0),("B",1),("C",2),("D",3),("A_return",0)]
 ms=["fast_only","ungated_fusion","always_merge","boundary_gate"]
 fast={m:np.zeros(12) for m in ms}; slow={m:np.zeros(12) for m in ms}
 buf={m:{c:[] for c in range(4)} for m in ms}
 val={c:task(r,c,256,noise) for c in range(4)}
 rows=[]; decisions=[]
 for ph,c in phases:
  for win in range(24):
   X,y=task(r,c,16,noise)
   for m in ms:
    fast[m]=update(fast[m],X,y,.075); buf[m][c].append((X.copy(),y.copy()))
    if len(buf[m][c])>240: buf[m][c].pop(0)
   if (win+1)%4==0:
    for m in ms:
     chunks=[]
     for cc in range(4):
      pool=buf[m][cc]
      if pool:
       ix=np.linspace(0,len(pool)-1,min(24,len(pool)),dtype=int)
       chunks.extend([pool[j] for j in ix])
     if chunks:
      XR=np.concatenate([z[0] for z in chunks]); yr=np.concatenate([z[1] for z in chunks]); sw=slow[m].copy()
      for _ in range(12):
       ix=r.permutation(len(yr)); sw=update(sw,XR[ix],yr[ix],.035)
      slow[m]=sw
      if m=="always_merge": fast[m]=.75*fast[m]+.25*slow[m]
      if m=="boundary_gate":
       bef=[mse(fast[m],*val[k]) for k in range(4)]
       cand=.75*fast[m]+.25*slow[m]; aft=[mse(cand,*val[k]) for k in range(4)]
       gain=np.mean(bef)-np.mean(aft); worst=max(a-b for a,b in zip(aft,bef))
       ok=int(gain>.001 and worst<.008)
       decisions.append((seed,noise,ph,win+1,gain,worst,ok))
       if ok: fast[m]=cand
   for m in ms:
    w=.5*fast[m]+.5*slow[m] if m=="ungated_fusion" else fast[m]
    rows.append((seed,noise,ph,win+1,m,mse(w,X,y),mse(w,*val[c])))
 return rows,decisions
def main(out,seeds):
 out=Path(out); out.mkdir(parents=True,exist_ok=True); rr=[]; dd=[]
 for noise in [.05,.15,.30]:
  for i in range(seeds):
   a,b=stream(30000+int(noise*1000)*100+i,noise); rr+=a; dd+=b
 df=pd.DataFrame(rr,columns=["seed","noise","phase","window","method","online_mse","context_mse"])
 dg=pd.DataFrame(dd,columns=["seed","noise","phase","window","global_gain","worst_context_regression","accepted"])
 df.to_csv(out/"omega_info_30_raw.csv",index=False); dg.to_csv(out/"omega_info_30_gate_decisions.csv",index=False)
 df.groupby(["noise","method"]).agg(online_mse=("online_mse","mean"),context_mse=("context_mse","mean"),context_mse_sd=("context_mse","std")).reset_index().to_csv(out/"omega_info_30_summary.csv",index=False)
 df.groupby(["noise","phase","method"]).agg(online_mse=("online_mse","mean"),context_mse=("context_mse","mean")).reset_index().to_csv(out/"omega_info_30_phase_summary.csv",index=False)
 dg.groupby("noise").agg(decisions=("accepted","size"),accepted=("accepted","sum"),acceptance_rate=("accepted","mean"),mean_gain=("global_gain","mean"),mean_worst_regression=("worst_context_regression","mean")).reset_index().to_csv(out/"omega_info_30_gate_summary.csv",index=False)
 sm=df.groupby(["noise","seed","method"]).context_mse.mean().unstack(); cc=[]
 for no in [.05,.15,.30]:
  s=sm.loc[no]
  for a,b in [("boundary_gate","fast_only"),("boundary_gate","always_merge"),("boundary_gate","ungated_fusion"),("always_merge","fast_only"),("ungated_fusion","fast_only")]:
   d=(s[a]-s[b]).values; se=d.std(ddof=1)/np.sqrt(len(d))
   cc.append((no,a,b,len(d),d.mean(),d.mean()-1.96*se,d.mean()+1.96*se,ttest_rel(s[a],s[b]).pvalue))
 pd.DataFrame(cc,columns=["noise","method_a","method_b","n","delta_mse","ci_low","ci_high","p_value"]).to_csv(out/"omega_info_30_paired_comparisons.csv",index=False)
if __name__=="__main__":
 p=argparse.ArgumentParser(); p.add_argument("--out",default="."); p.add_argument("--seeds",type=int,default=60); a=p.parse_args(); main(a.out,a.seeds)

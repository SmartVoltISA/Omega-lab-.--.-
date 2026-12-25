import numpy as np, pandas as pd
from pathlib import Path
from scipy import stats
from sklearn.cluster import KMeans

CAPACITY=4
NOISES=[0.25,0.60,1.00]
SEEDS=range(15000,15060)
BLOCKS=[
 ("A","pre"),("B","pre"),("C1","pre"),("C2","pre"),
 ("D","pre"),("E","pre"),("C1","pre"),("C2","pre"),
 ("A","pre"),("B","pre"),("D","pre"),("E","pre"),
 ("C1","merge"),("C2","merge"),("C1","merge"),("C2","merge"),
 ("A","pre"),("B","pre")
]
BLOCK_SIZE=16
CUES={
 "A":np.array([-3.,0.]), "B":np.array([3.,0.]),
 "C1":np.array([0.,2.]), "C2":np.array([0.,2.]),
 "D":np.array([-3.,3.]), "E":np.array([3.,3.])
}
RESP_PRE={
 "A":np.array([-2.,-1.]), "B":np.array([2.,1.]),
 "C1":np.array([-2.,1.]), "C2":np.array([2.,-1.]),
 "D":np.array([-1.,2.]), "E":np.array([1.,-2.])
}
RESP_MERGE={"C1":np.array([0.,0.]),"C2":np.array([0.,0.])}

def stream(seed,noise):
    rng=np.random.default_rng(seed)
    rows=[]; pc=np.zeros(2); py=np.zeros(2)
    for bi,(ctx,phase) in enumerate(BLOCKS):
        for j in range(BLOCK_SIZE):
            cue=CUES[ctx]+rng.normal(0,noise,2)
            centre=RESP_MERGE[ctx] if phase=="merge" and ctx in RESP_MERGE else RESP_PRE[ctx]
            y=centre+rng.normal(0,noise,2)
            rows.append(dict(ctx=ctx,phase=phase,block=bi,cue=cue.copy(),y=y.copy(),
                             pc=pc.copy(),py=py.copy(),true_y=centre.copy()))
            pc,py=cue.copy(),y.copy()
    return rows

def vec(r,channel):
    if channel=="state": return r["cue"].copy()
    if channel=="trajectory": return np.r_[r["pc"],r["py"]]
    if channel=="combined": return np.r_[r["cue"],r["pc"],r["py"]]
    if channel=="dynamic": return np.r_[r["cue"],r["pc"],r["py"]]
    raise ValueError(channel)

class Memory:
    def __init__(self,noise,channel,capacity=CAPACITY,dynamic=False):
        self.noise=noise; self.channel=channel; self.capacity=capacity; self.dynamic=dynamic
        self.slots=[]; self.clock=0; self.split_events=0; self.merge_events=0; self.evictions=0
        self.events=[]
    @staticmethod
    def centroid(a): return np.mean(np.asarray(a),axis=0)
    def mean_slot(self,s,key): return s["sum_"+key]/s["n"]
    def predict(self,x):
        if not self.slots: return np.zeros(2),None
        ds=[np.sqrt(np.mean((x-self.mean_slot(s,"X"))**2)) for s in self.slots]
        k=int(np.argmin(ds))
        if ds[k] > 2.6*self.noise:
            all_y=[y for s in self.slots for y in s["Y"]]
            return (self.centroid(all_y) if all_y else np.zeros(2)),None
        return self.mean_slot(self.slots[k],"Y"),k
    def make_slot(self,x,r):
        y=r["y"].copy(); cue=r["cue"].copy(); xx=x.copy()
        return {"X":[xx],"Y":[y],"cues":[cue],"labels":[r["ctx"]],"last":self.clock,
                "n":1,"sum_X":xx.copy(),"sum_Y":y.copy(),"sum_cues":cue.copy()}
    def update(self,x,r,seed,idx):
        self.clock+=1; y=r["y"]
        if not self.slots:
            self.slots.append(self.make_slot(x,r)); return
        ds=[np.sqrt(np.mean((x-self.mean_slot(s,"X"))**2)) for s in self.slots]
        k=int(np.argmin(ds))
        if ds[k] > 2.6*self.noise:
            if len(self.slots)>=self.capacity:
                old=min(range(len(self.slots)),key=lambda z:self.slots[z]["last"])
                self.slots.pop(old); self.evictions+=1
            self.slots.append(self.make_slot(x,r))
        else:
            q=self.slots[k]; q["X"].append(x.copy()); q["Y"].append(y.copy())
            q["cues"].append(r["cue"].copy()); q["labels"].append(r["ctx"]); q["last"]=self.clock
            q["n"]+=1; q["sum_X"]+=x; q["sum_Y"]+=y; q["sum_cues"]+=r["cue"]
        if self.dynamic:
            self.split_if_bimodal(seed,idx); self.merge_if_compatible(seed,idx)
    def split_if_bimodal(self,seed,idx):
        if len(self.slots)>=self.capacity: return
        for i,q in enumerate(list(self.slots)):
            Y=np.asarray(q["Y"])
            if len(Y)<28 or len(Y)%16!=0: continue
            km=KMeans(n_clusters=2,n_init=1,random_state=11,algorithm="lloyd").fit(Y)
            labels=km.labels_; counts=np.bincount(labels,minlength=2)
            sep=np.sqrt(np.mean((km.cluster_centers_[0]-km.cluster_centers_[1])**2))
            if counts.min()>=8 and sep>2.15*self.noise:
                X=np.asarray(q["X"]); cues=np.asarray(q["cues"]); labs=np.asarray(q["labels"])
                parts=[]
                for lab in (0,1):
                    mask=labels==lab; xx=X[mask]; yy=Y[mask]; cc=cues[mask]
                    parts.append({"X":list(xx),"Y":list(yy),"cues":list(cc),"labels":list(labs[mask]),
                                  "last":q["last"],"n":len(xx),"sum_X":xx.sum(axis=0),
                                  "sum_Y":yy.sum(axis=0),"sum_cues":cc.sum(axis=0)})
                maj=[max(set(p["labels"]),key=p["labels"].count) for p in parts]
                false=(maj[0]==maj[1])
                self.slots[i]=parts[0]; self.slots.append(parts[1])
                self.split_events+=1; self.events.append(("split",seed,idx,false)); break
    def merge_if_compatible(self,seed,idx):
        for i in range(len(self.slots)):
            for j in range(i+1,len(self.slots)):
                a,b=self.slots[i],self.slots[j]
                cue_dist=np.sqrt(np.mean((self.mean_slot(a,"cues")-self.mean_slot(b,"cues"))**2))
                y_dist=np.sqrt(np.mean((self.mean_slot(a,"Y")-self.mean_slot(b,"Y"))**2))
                if cue_dist < 0.80 and y_dist < 0.80:
                    la=set(a["labels"]); lb=set(b["labels"])
                    def latent_response(lab):
                        if lab in ("C1","C2") and idx >= 12*BLOCK_SIZE: return RESP_MERGE[lab]
                        return RESP_PRE[lab]
                    false=any(np.sqrt(np.mean((latent_response(x)-latent_response(y))**2))>0.8
                              for x in la for y in lb)
                    intended=(idx >= 12*BLOCK_SIZE and
                              (("C1" in la and "C2" in lb) or ("C2" in la and "C1" in lb)))
                    a["X"].extend(b["X"]); a["Y"].extend(b["Y"]); a["cues"].extend(b["cues"])
                    a["labels"].extend(b["labels"]); a["last"]=max(a["last"],b["last"])
                    a["n"]+=b["n"]; a["sum_X"]+=b["sum_X"]; a["sum_Y"]+=b["sum_Y"]; a["sum_cues"]+=b["sum_cues"]
                    self.slots.pop(j); self.merge_events+=1
                    self.events.append(("merge",seed,idx,false,intended)); return

def run_one(seed,noise):
    rows=stream(seed,noise); results=[]
    methods=["state_only","trajectory_only","combined_fixed","adaptive_gate","dynamic_memory","no_memory","oracle"]
    models={m:Memory(noise,{"state_only":"state","trajectory_only":"trajectory",
              "combined_fixed":"combined","dynamic_memory":"dynamic"}.get(m,"state"),dynamic=(m=="dynamic_memory"))
            for m in ["state_only","trajectory_only","combined_fixed","dynamic_memory"]}
    # adaptive has independent channel memories; causal gate uses exponentially weighted past squared error
    gate_models={"state":Memory(noise,"state"),"trajectory":Memory(noise,"trajectory")}
    gate_loss={"state":1e6,"trajectory":1e6}; gate_alpha=.08
    gate_choices={"state":0,"trajectory":0}
    premature_C_alias=False; postconvergence_C_alias=False
    histories={m:[] for m in methods}
    final_A_start=(len(BLOCKS)-2)*BLOCK_SIZE
    for i,r in enumerate(rows):
        for m,model in models.items():
            ch={"state_only":"state","trajectory_only":"trajectory","combined_fixed":"combined","dynamic_memory":"dynamic"}[m]
            x=vec(r,ch); pred,_=model.predict(x)
            err=float(np.mean((pred-r["y"])**2)); histories[m].append(err)
            model.update(x,r,seed,i)
            if m=="dynamic_memory":
                co_resident=any(("C1" in set(sl["labels"]) and "C2" in set(sl["labels"])) for sl in model.slots)
                if co_resident and i < 12*BLOCK_SIZE: premature_C_alias=True
                if co_resident and i >= 12*BLOCK_SIZE: postconvergence_C_alias=True
        # adaptive gate selects using only previous observed prediction losses
        ps={}
        for ch,mm in gate_models.items():
            xx=vec(r,ch); ps[ch]=mm.predict(xx)[0]
        chosen=min(gate_loss,key=gate_loss.get)
        gate_choices[chosen]+=1
        pred=ps[chosen]; e=float(np.mean((pred-r["y"])**2)); histories["adaptive_gate"].append(e)
        for ch,mm in gate_models.items():
            ee=float(np.mean((ps[ch]-r["y"])**2))
            gate_loss[ch]=(1-gate_alpha)*gate_loss[ch]+gate_alpha*ee
            mm.update(vec(r,ch),r,seed,i)
        # baselines
        if i==0: global_y=[]; by={k:[] for k in CUES}
        pred=np.mean(global_y,axis=0) if global_y else np.zeros(2)
        histories["no_memory"].append(float(np.mean((pred-r["y"])**2)))
        opred=np.mean(by[r["ctx"]],axis=0) if by[r["ctx"]] else (np.mean(global_y,axis=0) if global_y else np.zeros(2))
        histories["oracle"].append(float(np.mean((opred-r["y"])**2)))
        global_y.append(r["y"].copy()); by[r["ctx"]].append(r["y"].copy())
    # A is deliberately absent for 6 intervening blocks before return at last 2 blocks? A returns in block16.
    # final A block is block16; latency threshold based on per-observation error.
    Astart=16*BLOCK_SIZE
    for m in methods:
        arr=np.asarray(histories[m])
        final=arr[Astart:Astart+BLOCK_SIZE]
        threshold=max(0.50,2*noise**2)
        hit=np.where(final<threshold)[0]
        model=models.get(m)
        results.append(dict(seed=seed,noise=noise,method=m,mse=float(arr.mean()),
            final_A_mse=float(final.mean()),
            A_recovery_latency=int(hit[0]) if len(hit) else BLOCK_SIZE,
            evictions=model.evictions if model else np.nan,
            splits=model.split_events if model else np.nan,
            merges=model.merge_events if model else np.nan,
            final_slots=len(model.slots) if model else np.nan))
    dyn=models["dynamic_memory"]
    false_splits=sum(1 for e in dyn.events if e[0]=="split" and e[3])
    false_merges=sum(1 for e in dyn.events if e[0]=="merge" and e[3])
    intended_merges=sum(1 for e in dyn.events if e[0]=="merge" and len(e)>4 and e[4])
    diag=dict(seed=seed,noise=noise,split_events=dyn.split_events,merge_events=dyn.merge_events,
              intended_C1_C2_merges=intended_merges,
              false_split_events=false_splits,false_merge_events=false_merges,
              premature_C1_C2_alias=premature_C_alias,
              postconvergence_C1_C2_co_resident=postconvergence_C_alias,
              adaptive_state_choices=gate_choices["state"],
              adaptive_trajectory_choices=gate_choices["trajectory"])
    return results,diag

all_rows=[]; diags=[]
for n in NOISES:
    for s in SEEDS:
        rr,dd=run_one(s,n); all_rows.extend(rr); diags.append(dd)
raw=pd.DataFrame(all_rows); diag=pd.DataFrame(diags)
summary=raw.groupby(["noise","method"]).agg(mse_mean=("mse","mean"),mse_sd=("mse","std"),
    final_A_mse_mean=("final_A_mse","mean"),A_recovery_latency_mean=("A_recovery_latency","mean"),
    evictions_mean=("evictions","mean"),splits_mean=("splits","mean"),merges_mean=("merges","mean"),
    final_slots_mean=("final_slots","mean")).reset_index()
def paired(a,b,n,metric="mse"):
    p=raw[(raw.noise==n)&raw.method.isin([a,b])].pivot(index="seed",columns="method",values=metric)
    d=p[a]-p[b]; se=stats.sem(d); ci=stats.t.interval(.95,len(d)-1,loc=d.mean(),scale=se) if se>0 else (d.mean(),d.mean())
    return dict(noise=n,comparison=f"{a} - {b}",metric=metric,n=len(d),mean_delta=float(d.mean()),
        ci_low=float(ci[0]),ci_high=float(ci[1]),p_value=float(stats.ttest_rel(p[a],p[b]).pvalue))
comps=[]
for n in NOISES:
    for a,b in [("combined_fixed","adaptive_gate"),("combined_fixed","dynamic_memory"),
                ("state_only","adaptive_gate"),("trajectory_only","adaptive_gate"),
                ("dynamic_memory","trajectory_only")]:
        comps.append(paired(a,b,n))
outdir=Path(__file__).resolve().parent
raw.to_csv(outdir/"omega_info_15_raw.csv",index=False)
summary.to_csv(outdir/"omega_info_15_summary.csv",index=False)
pd.DataFrame(comps).to_csv(outdir/"omega_info_15_paired_comparisons.csv",index=False)
diag.to_csv(outdir/"omega_info_15_event_diagnostics.csv",index=False)
print("raw rows",len(raw),"streams",len(diag))
print(summary.to_string(index=False))
print("event totals",diag[["split_events","merge_events","false_split_events","false_merge_events"]].sum().to_dict())
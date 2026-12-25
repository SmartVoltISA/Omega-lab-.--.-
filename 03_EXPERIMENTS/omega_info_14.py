import numpy as np
import pandas as pd
from scipy import stats
from sklearn.cluster import KMeans

CONTEXTS = {
    "A": (np.array([-2., 0.]), np.array([-1.5, -1.])),
    "B": (np.array([2., 0.]), np.array([1.5, 1.])),
    "C1": (np.array([0., 2.]), np.array([-2., 1.])),
    "C2": (np.array([0., 2.]), np.array([2., -1.])),
}
BLOCK_SEQUENCE = ["A","B","A","C1","C2","C1","C2","B","A"]
BLOCK_SIZE = 20
NOISE_LEVELS = [0.25, 0.60, 1.00]
SEEDS = range(14000, 14060)
CAPACITY = 4

def generate_stream(seed, noise):
    rng=np.random.default_rng(seed); rows=[]
    pc=np.zeros(2); pr=np.zeros(2)
    for bi,ctx in enumerate(BLOCK_SEQUENCE):
        cm,rm=CONTEXTS[ctx]
        for j in range(BLOCK_SIZE):
            cue=cm+rng.normal(0,noise,2)
            resp=rm+rng.normal(0,noise,2)
            rows.append(dict(context=ctx,block=bi,within=j,cue=cue,response=resp,
                             prev_cue=pc.copy(),prev_response=pr.copy()))
            pc,pr=cue.copy(),resp.copy()
    return rows

def feature(row, method, shuffled, idx):
    if method=="state_only": return row["cue"].copy()
    if method=="trajectory_only": return np.r_[row["prev_cue"],row["prev_response"]]
    if method in ("combined_fixed","dynamic_combined"): return np.r_[row["cue"],row["prev_cue"],row["prev_response"]]
    if method=="shuffled_trajectory": return np.r_[row["cue"],shuffled[idx]]
    raise ValueError(method)

class PrototypeMemory:
    def __init__(self, noise, dynamic=False):
        self.noise=noise; self.dynamic=dynamic; self.clusters=[]; self.global_y=[]
        self.threshold=2.8*noise; self.split_threshold=2.0*noise
        self.splits=0; self.merges=0
    @staticmethod
    def centroid(a): return np.mean(np.asarray(a),axis=0)
    def predict(self,x):
        if not self.clusters: return np.zeros(2),None
        ds=[np.sqrt(np.mean((x-self.centroid(c["X"]))**2)) for c in self.clusters]
        k=int(np.argmin(ds))
        if ds[k]>self.threshold:
            return (self.centroid(self.global_y) if self.global_y else np.zeros(2)),None
        return self.centroid(self.clusters[k]["Y"]),k
    def update(self,x,y):
        self.global_y.append(y.copy())
        if not self.clusters:
            self.clusters.append({"X":[x.copy()],"Y":[y.copy()]}); return
        ds=[np.sqrt(np.mean((x-self.centroid(c["X"]))**2)) for c in self.clusters]
        k=int(np.argmin(ds))
        if ds[k]>self.threshold and len(self.clusters)<CAPACITY:
            self.clusters.append({"X":[x.copy()],"Y":[y.copy()]})
        else:
            self.clusters[k]["X"].append(x.copy()); self.clusters[k]["Y"].append(y.copy())
        if self.dynamic:
            self.split_if_bimodal(); self.merge_if_compatible()
    def split_if_bimodal(self):
        if len(self.clusters)>=CAPACITY: return
        for i,c in enumerate(list(self.clusters)):
            Y=np.asarray(c["Y"])
            if len(Y)<32: continue
            km=KMeans(n_clusters=2,n_init=5,random_state=17).fit(Y)
            labels=km.labels_; counts=np.bincount(labels,minlength=2)
            sep=np.sqrt(np.mean((km.cluster_centers_[0]-km.cluster_centers_[1])**2))
            if counts.min()>=10 and sep>self.split_threshold:
                X=np.asarray(c["X"])
                self.clusters[i]={"X":list(X[labels==0]),"Y":list(Y[labels==0])}
                self.clusters.append({"X":list(X[labels==1]),"Y":list(Y[labels==1])})
                self.splits+=1; break
    def merge_if_compatible(self):
        changed=True
        while changed:
            changed=False
            for i in range(len(self.clusters)):
                for j in range(i+1,len(self.clusters)):
                    a,b=self.clusters[i],self.clusters[j]
                    dx=np.sqrt(np.mean((self.centroid(a["X"])-self.centroid(b["X"]))**2))
                    dy=np.sqrt(np.mean((self.centroid(a["Y"])-self.centroid(b["Y"]))**2))
                    if dx<.75*self.noise and dy<.75*self.noise:
                        a["X"].extend(b["X"]); a["Y"].extend(b["Y"])
                        self.clusters.pop(j); self.merges+=1; changed=True; break
                if changed: break

def evaluate(seed,noise):
    rows=generate_stream(seed,noise); rng=np.random.default_rng(seed+900000)
    temporal=[np.r_[r["prev_cue"],r["prev_response"]] for r in rows]
    perm=rng.permutation(len(rows)); shuffled=[temporal[p] for p in perm]
    out=[]
    methods=["state_only","trajectory_only","combined_fixed","dynamic_combined","shuffled_trajectory"]
    for method in methods:
        mem=PrototypeMemory(noise,dynamic=(method=="dynamic_combined"))
        errs=[]
        for i,r in enumerate(rows):
            x=feature(r,method,shuffled,i); pred,_=mem.predict(x)
            errs.append(float(np.mean((pred-r["response"])**2)))
            mem.update(x,r["response"])
        start=(len(BLOCK_SEQUENCE)-1)*BLOCK_SIZE; final=np.asarray(errs[start:])
        hits=np.where(final<max(.5,2*noise**2))[0]
        out.append(dict(seed=seed,noise=noise,method=method,mse=np.mean(errs),
                        final_A_mse=np.mean(final),A_recovery_latency=int(hits[0]) if len(hits) else BLOCK_SIZE,
                        clusters_final=len(mem.clusters),cluster_count_max=len(mem.clusters),
                        split_events=mem.splits if mem.dynamic else 0,
                        merge_events=mem.merges if mem.dynamic else 0))
    for method in ["no_memory","oracle"]:
        gy=[]; by={k:[] for k in CONTEXTS}; errs=[]
        for r in rows:
            if method=="no_memory": pred=np.mean(gy,axis=0) if gy else np.zeros(2)
            else: pred=np.mean(by[r["context"]],axis=0) if by[r["context"]] else (np.mean(gy,axis=0) if gy else np.zeros(2))
            errs.append(float(np.mean((pred-r["response"])**2)))
            gy.append(r["response"].copy()); by[r["context"]].append(r["response"].copy())
        start=(len(BLOCK_SEQUENCE)-1)*BLOCK_SIZE; final=np.asarray(errs[start:])
        hits=np.where(final<max(.5,2*noise**2))[0]
        out.append(dict(seed=seed,noise=noise,method=method,mse=np.mean(errs),
                        final_A_mse=np.mean(final),A_recovery_latency=int(hits[0]) if len(hits) else BLOCK_SIZE,
                        clusters_final=np.nan,cluster_count_max=np.nan,split_events=0,merge_events=0))
    return out

rows=[]
for noise in NOISE_LEVELS:
    for seed in SEEDS: rows.extend(evaluate(seed,noise))
raw=pd.DataFrame(rows)
summary=(raw.groupby(["noise","method"]).agg(mse_mean=("mse","mean"),mse_sd=("mse","std"),
        final_A_mse_mean=("final_A_mse","mean"),A_recovery_latency_mean=("A_recovery_latency","mean"),
        clusters_final_mean=("clusters_final","mean")).reset_index())
def paired(a,b,noise):
    p=raw[(raw.noise==noise)&raw.method.isin([a,b])].pivot(index="seed",columns="method",values="mse")
    d=p[a]-p[b]; n=len(d); se=stats.sem(d)
    ci=(float(d.mean()),float(d.mean())) if se==0 else stats.t.interval(.95,n-1,loc=d.mean(),scale=se)
    pv=stats.ttest_rel(p[a],p[b]).pvalue
    return dict(noise=noise,comparison=f"{a} - {b}",metric="mse",n=n,mean_delta=d.mean(),
                ci_low=ci[0],ci_high=ci[1],p_value=pv)
comparisons=[]
for n in NOISE_LEVELS:
    for a,b in [("combined_fixed","dynamic_combined"),("combined_fixed","trajectory_only"),
                ("combined_fixed","state_only"),("combined_fixed","no_memory"),
                ("shuffled_trajectory","trajectory_only")]:
        comparisons.append(paired(a,b,n))
raw.to_csv("omega_info_14_raw.csv",index=False)
summary.to_csv("omega_info_14_summary.csv",index=False)
pd.DataFrame(comparisons).to_csv("omega_info_14_paired_comparisons.csv",index=False)
print("completed",len(raw),"rows")
print(summary.to_string(index=False))

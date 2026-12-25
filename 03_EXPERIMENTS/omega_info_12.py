#!/usr/bin/env python3
"""Ω-INFO-12 pilot: online context clustering and trajectory-feature ablation.
Synthetic stream with recurring A/B and two contexts C1/C2 that share cues
but have different response signatures. This pilot does NOT implement a
separate trajectory graph; it tests whether raw/smoothed trajectory features
help or destabilize online context clustering.
Run: python omega_info_12.py
"""
import numpy as np, pandas as pd
from sklearn.metrics import adjusted_rand_score

def simulate(seed, noise, mode, trajectory):
    rng=np.random.default_rng(seed)
    spec={"A":([-2,0],[-1,-1]),"B":([2,0],[1,1]),
          "C1":([0,2],[-2,1]),"C2":([0,2],[2,-1])}
    sequence=["A"]*12+["B"]*12+["A"]*12+["C1"]*12+["C2"]*12+["C1"]*12+["A"]*12
    X=[];Y=[];labels=[]
    for label in sequence:
        cx,ry=map(np.array,spec[label])
        for _ in range(8):
            xx=cx+rng.normal(0,noise,2)
            yy=ry+.25*(xx-cx)+rng.normal(0,noise,2)
            X.append(xx);Y.append(yy);labels.append(label)
    X=np.array(X);Y=np.array(Y);labels=np.array(labels)
    full=np.c_[X,Y]
    features=full.copy() if mode=="cue_response" else X.copy()
    if trajectory:
        # Smooth displacement across 8-sample windows; not pointwise derivative.
        deltas=[]
        for start in range(0,len(full),8):
            current=full[start:start+8].mean(0)
            previous=full[max(0,start-8):start].mean(0) if start else np.zeros(4)
            deltas.extend([current-previous]*8)
        features=np.c_[features,np.array(deltas)]
    features=features/(features.std(0)+1e-9)
    threshold=1.55
    if trajectory: threshold*=1.2
    centers=[];counts=[];assign=[]
    for z in features:
        if not centers:
            centers=[z.copy()];counts=[1];assign.append(0);continue
        distances=np.linalg.norm(np.asarray(centers)-z,axis=1)
        k=int(distances.argmin())
        if distances[k]>threshold:
            centers.append(z.copy());counts.append(1);k=len(centers)-1
        else:
            counts[k]+=1
            centers[k]+=(z-centers[k])/counts[k]
        assign.append(k)
    keep=[i for i,count in enumerate(counts) if count>=4]
    centers=np.asarray([centers[i] for i in keep])
    assign=np.argmin(((features[:,None,:]-centers[None,:,:])**2).sum(2),axis=1)
    return adjusted_rand_score(labels,assign),len(np.unique(assign))

def main():
    rows=[]
    for noise in (0.25,0.60,1.00):
        for seed in range(100,130):
            for mode,trajectory in (("cue_only",False),("cue_response",False),("cue_response",True)):
                ari,k=simulate(seed,noise,mode,trajectory)
                rows.append(dict(seed=seed,noise_sd=noise,mode=mode,
                                 trajectory_feature=trajectory,ari=ari,cluster_count=k))
    frame=pd.DataFrame(rows)
    frame.to_csv("omega_info_12_seed_results.csv",index=False)
    summary=frame.groupby(["noise_sd","mode","trajectory_feature"],as_index=False).agg(
        mean_ari=("ari","mean"),sd_ari=("ari","std"),
        mean_cluster_count=("cluster_count","mean"),
        sd_cluster_count=("cluster_count","std"),n=("seed","count"))
    summary.to_csv("omega_info_12_summary.csv",index=False)
    print(summary.to_string(index=False))
if __name__=="__main__": main()

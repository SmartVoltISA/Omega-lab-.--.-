import numpy as np
import pandas as pd

def run(seed, policy, n=30, degree_cap=4, steps=3000):
    rng = np.random.default_rng(seed)
    weights = {}; adjacency = [set() for _ in range(n)]
    degree = np.zeros(n, dtype=int)
    accepted = rejected = removed = 0
    def add(edge, strength):
        weights[edge] = strength
        a,b=edge; adjacency[a].add(edge); adjacency[b].add(edge)
        degree[a]+=1; degree[b]+=1
    def drop(edge):
        a,b=edge; del weights[edge]; adjacency[a].remove(edge); adjacency[b].remove(edge)
        degree[a]-=1; degree[b]-=1
    for _ in range(steps):
        for edge in list(weights):
            weights[edge] *= 0.998
            if weights[edge] < 0.015: drop(edge)
        x,y=map(int,rng.choice(n,2,replace=False))
        edge=(min(x,y),max(x,y))
        if edge in weights:
            weights[edge]=min(1.0,weights[edge]+0.08); continue
        saturated=[v for v in (x,y) if degree[v]>=degree_cap]
        if not saturated:
            add(edge,0.10); accepted+=1
        elif policy=='no_rewire':
            rejected+=1
        elif policy=='one_edge_only':
            if len(saturated)==1 and adjacency[saturated[0]]:
                victim=min(adjacency[saturated[0]],key=lambda e:weights[e])
                drop(victim); removed+=1; add(edge,0.10); accepted+=1
            else: rejected+=1
        elif policy=='two_edge_rewire':
            victims=[]
            for v in saturated:
                if not adjacency[v]: victims=[]; break
                victim=min(adjacency[v],key=lambda e:weights[e])
                if victim not in victims: victims.append(victim)
            if victims:
                for victim in victims: drop(victim); removed+=1
                add(edge,0.10); accepted+=1
            else: rejected+=1
    strengths=np.array(list(weights.values()))
    return {'policy':policy,'seed':seed,'edges':len(weights),
            'mean_strength':float(strengths.mean()) if len(strengths) else 0.0,
            'isolated':int((degree==0).sum()),'degree_sd':float(degree.std()),
            'nodes_at_cap':int((degree==degree_cap).sum()),
            'accepted':accepted,'rejected':rejected,'removed':removed}

if __name__=='__main__':
    rows=[run(seed,policy) for policy in ('no_rewire','one_edge_only','two_edge_rewire') for seed in range(30)]
    df=pd.DataFrame(rows)
    summary=df.groupby('policy').agg(
        runs=('seed','count'),edges=('edges','mean'),
        mean_strength=('mean_strength','mean'),isolated=('isolated','mean'),
        degree_sd=('degree_sd','mean'),nodes_at_cap=('nodes_at_cap','mean'),
        accepted=('accepted','mean'),rejected=('rejected','mean'),
        removed=('removed','mean')).reset_index()
    print(summary.to_string(index=False,float_format=lambda x:f'{x:.4f}'))
    df.to_csv('omega_rewire_policy_runs.csv',index=False)
    summary.to_csv('omega_rewire_policy_summary.csv',index=False)
import itertools, random, math, statistics, json

N=6
X=list(itertools.product([0,1], repeat=N))

# Candidate rules: parity, threshold, conjunction and disjunction over nonempty feature subsets.
C=[]
for mask in range(1,1<<N):
    inds=[i for i in range(N) if mask>>i&1]
    C.append((f'parity:{mask}', lambda x, inds=inds: sum(x[i] for i in inds)%2, 1+len(inds)))
    C.append((f'and:{mask}', lambda x, inds=inds: int(all(x[i] for i in inds)), 1+len(inds)))
    C.append((f'or:{mask}', lambda x, inds=inds: int(any(x[i] for i in inds)), 1+len(inds)))
for k in range(1,N+1):
    C.append((f'threshold:{k}', lambda x,k=k: int(sum(x)>=k), 1+k))

# Remove duplicate truth tables, retaining simplest description.
uniq={}
for name,fn,cost in C:
    tab=tuple(fn(x) for x in X)
    if tab not in uniq or cost<uniq[tab][1]:
        uniq[tab]=(name,cost,tab)
C2=[(v[0],v[1],v[2]) for v in uniq.values()]

def run_episode(seed, noise=0.0):
    rng=random.Random(seed)
    true_name,true_cost,true_tab=rng.choice(C2)
    y=list(true_tab)
    ids=list(range(len(X))); rng.shuffle(ids)
    train_ids=ids[:32]; test_ids=ids[32:]
    train=[]
    for j in train_ids:
        yy=y[j]
        if rng.random()<noise: yy=1-yy
        train.append((X[j],yy))
    # System A: answer memory; unseen inputs use majority label.
    bank={x:yy for x,yy in train}
    maj=int(sum(yy for _,yy in train)>=len(train)/2)
    pred_a=[bank.get(X[j],maj) for j in test_ids]
    # System B: select the simplest candidate with minimum training error.
    scored=[]
    for name,cost,tab in C2:
        err=sum(tab[X.index(x)]!=yy for x,yy in train)
        scored.append((err,cost,name,tab))
    best=min(scored,key=lambda z:(z[0],z[1],z[2]))
    pred_b=[best[3][j] for j in test_ids]
    ya=[y[j] for j in test_ids]
    acc_a=sum(p==t for p,t in zip(pred_a,ya))/len(ya)
    acc_b=sum(p==t for p,t in zip(pred_b,ya))/len(ya)
    return acc_a,acc_b,best[0],best[2]==true_name

def summarize(noise, episodes=1000):
    rows=[run_episode(100000+i,noise) for i in range(episodes)]
    a=[r[0] for r in rows]; b=[r[1] for r in rows]
    dif=[v-u for u,v in zip(a,b)]
    def ci(vals):
        m=statistics.mean(vals); s=statistics.stdev(vals)
        half=1.96*s/math.sqrt(len(vals))
        return [m-half,m+half]
    return {
      'noise':noise,'episodes':episodes,
      'baseline_lookup_accuracy':statistics.mean(a),
      'omega_rule_induction_accuracy':statistics.mean(b),
      'mean_accuracy_difference':statistics.mean(dif),
      'baseline_95ci':ci(a),'omega_95ci':ci(b),
      'difference_95ci_normal':ci(dif),
      'omega_exact_rule_recovery_rate':statistics.mean(r[3] for r in rows),
      'omega_mean_training_errors':statistics.mean(r[2] for r in rows)
    }

results=[summarize(0.0),summarize(0.10)]
print(json.dumps({
 'candidate_rules':len(C2),'input_space':len(X),
 'train_examples_per_episode':32,'test_examples_per_episode':32,
 'results':results
},indent=2))

def random_control(seed):
    rng=random.Random(seed)
    y=[rng.randint(0,1) for _ in X]
    ids=list(range(len(X))); rng.shuffle(ids)
    train_ids=ids[:32]; test_ids=ids[32:]
    train=[(X[j],y[j]) for j in train_ids]
    maj=int(sum(yy for _,yy in train)>=len(train)/2)
    pred_major=[maj for _ in test_ids]
    pred_knn=[]
    for j in test_ids:
        x=X[j]
        d=[(sum(a!=b for a,b in zip(x,tx)),yy) for tx,yy in train]
        md=min(z[0] for z in d)
        vals=[yy for dd,yy in d if dd==md]
        pred_knn.append(int(sum(vals)>=len(vals)/2))
    scored=[]
    for name,cost,tab in C2:
        err=sum(tab[X.index(x)]!=yy for x,yy in train)
        scored.append((err,cost,name,tab))
    best=min(scored,key=lambda z:(z[0],z[1],z[2]))
    pred_rule=[best[3][j] for j in test_ids]
    ya=[y[j] for j in test_ids]
    acc=lambda p:sum(a==b for a,b in zip(p,ya))/len(ya)
    return acc(pred_major),acc(pred_knn),acc(pred_rule),best[0]

rr=[random_control(200000+i) for i in range(1000)]
print('RANDOM_CONTROL',json.dumps({
 'episodes':len(rr),
 'majority_accuracy':statistics.mean(r[0] for r in rr),
 'nearest_neighbor_accuracy':statistics.mean(r[1] for r in rr),
 'omega_rule_search_accuracy':statistics.mean(r[2] for r in rr),
 'omega_mean_train_errors':statistics.mean(r[3] for r in rr)
},indent=2))

import itertools, random, statistics, json

N=6
X=list(itertools.product([0,1], repeat=N))
C=[]
for mask in range(1,1<<N):
    inds=[i for i in range(N) if mask>>i&1]
    C.append((f'parity:{mask}',lambda x,inds=inds:sum(x[i] for i in inds)%2,1+len(inds)))
    C.append((f'and:{mask}',lambda x,inds=inds:int(all(x[i] for i in inds)),1+len(inds)))
    C.append((f'or:{mask}',lambda x,inds=inds:int(any(x[i] for i in inds)),1+len(inds)))
for k in range(1,N+1):
    C.append((f'threshold:{k}',lambda x,k=k:int(sum(x)>=k),1+k))
uniq={}
for name,fn,cost in C:
    tab=tuple(fn(x) for x in X)
    if tab not in uniq or cost<uniq[tab][1]: uniq[tab]=(name,cost,tab)
rules=list(uniq.values())

def episode(seed,noise,k=3):
    rng=random.Random(seed)
    _,_,truth=rng.choice(rules); y=list(truth)
    ids=list(range(64)); rng.shuffle(ids)
    train_ids,test_ids=ids[:32],ids[32:]
    train=[]
    for j in train_ids:
        label=y[j]
        if rng.random()<noise: label=1-label
        train.append((X[j],label))
    preds=[]
    for j in test_ids:
        d=sorted((sum(a!=b for a,b in zip(X[j],xx)),label) for xx,label in train)
        near=d[:k]
        preds.append(int(sum(label for _,label in near)>=k/2))
    return sum(p==y[j] for p,j in zip(preds,test_ids))/len(test_ids)

out={
 'episodes':1000,
 'clean_k3_accuracy':statistics.mean(episode(300000+i,0.0) for i in range(1000)),
 'noise10_k3_accuracy':statistics.mean(episode(300000+i,0.10) for i in range(1000))
}
print(json.dumps(out,indent=2))

# Ω-Education 008: compact result-audit implementation
# Python 3; dependencies: numpy, pandas
import numpy as np, pandas as pd
K=12; NS=1600; NT=1600; NA=100; NTEST=1000
def latent(n,r): return r.binomial(1,.5,(n,K)).astype(float)
def encoder(r,non=False):
 return dict(a=r.uniform(1,2,K),b=r.uniform(-2,2,K),sd=r.uniform(.12,.35,K),
             mu=r.uniform(-2,2,6),nsd=r.uniform(.5,2,6),p=r.permutation(18),non=non)
def encode(z,r,e):
 cols=[r.normal(0,1,len(z)) if e['non'] else z[:,j]*e['a'][j]+e['b'][j]+r.normal(0,e['sd'][j],len(z)) for j in range(K)]
 cols += [r.normal(e['mu'][j],e['nsd'][j],len(z)) for j in range(6)]
 return np.column_stack(cols)[:,e['p']]
def labels(z,t,r,random=False): return r.binomial(1,.5,len(z)) if random else (z.mean(1)>=t).astype(int)
def ba(y,p):
 y=np.asarray(y);p=np.asarray(p)
 return ((p[y==1]==1).mean()+(p[y==0]==0).mean())/2
def split(x):
 s=np.sort(x);n=len(s);cs=s.cumsum();cs2=(s*s).cumsum();tot=((s-s.mean())**2).sum()+1e-12
 best=(-1,np.median(s))
 for i in np.unique(np.linspace(max(20,int(.08*n)),min(n-21,int(.92*n)),64).astype(int)):
  n1=i+1;n2=n-n1;a=cs[i]/n1;b=(cs[-1]-cs[i])/n2
  q=1-((cs2[i]-n1*a*a)+(cs2[-1]-cs2[i]-n2*b*b))/tot
  if q>best[0]: best=(q,(s[i]+s[i+1])/2)
 return best
def discover(X):
 st=[split(X[:,j]) for j in range(18)]; ix=np.argsort([x[0] for x in st])[-K:]
 return ix,np.array([st[j][1] for j in ix]),np.array([st[j][0] for j in ix])
def score(X,m): return (X[:,m[0]]>m[1]).mean(1)
def main():
 rows=[]
 for cond in ['shared','changed_low','changed_high','random_source','nonbimodal_target']:
  for seed in range(100):
   r=np.random.default_rng(2026123000+seed*17+sum(map(ord,cond)))
   zs=latent(NS,r);zv=latent(700,r);e=encoder(r)
   xs=encode(zs,r,e);xv=encode(zv,r,e);rnd=cond=='random_source'
   ys=labels(zs,.6,r,rnd);yv=labels(zv,.6,r,rnd);m=discover(xs)
   th=max(np.linspace(.05,.95,181),key=lambda t:ba(ys,score(xs,m)>=t))
   sb=ba(yv,score(xv,m)>=th)
   z=latent(NT+NTEST,r);te=encoder(r,cond=='nonbimodal_target');X=encode(z,r,te)
   tt={'changed_low':.35,'changed_high':.8}.get(cond,.6);yt=labels(z,tt,r)
   tm=discover(X[:NT]);pred=score(X,tm)>=th;ab=ba(yt[:NA],pred[:NA])
   q=float(np.median(tm[2]));ok=sb>=.65 and q>=.75; audited=ok and ab>=.65
   margin=np.abs(score(X[NT:],tm)-th);keep=margin>=.08
   rows.append([cond,seed,sb,q,ab,(pred[NT:]==yt[NT:]).mean(),int(ok),int(audited),keep.mean(),((pred[NT:]==yt[NT:])[keep]).mean() if audited and keep.any() else np.nan])
 d=pd.DataFrame(rows,columns=['condition','seed','source_ba','target_structure','audit_ba','transfer_accuracy','no_audit_accept','audited_accept','coverage','selective_accuracy'])
 d.to_csv('raw_trials.csv',index=False)
 print(d.groupby('condition').mean(numeric_only=True).to_string())
if __name__=='__main__': main()

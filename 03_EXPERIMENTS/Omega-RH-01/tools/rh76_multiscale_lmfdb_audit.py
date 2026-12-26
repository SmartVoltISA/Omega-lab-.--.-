#!/usr/bin/env python3
"""RH-76 reproducibility script. Requires Python 3, NumPy, SciPy.

Usage:
  python rh76_multiscale_lmfdb_audit.py --data-dir ./data --odlyzko zeros6.gz --output RH-76.json

Binary format follows the public LMFDB platt_zeros.py reader:
uint64 block count; per-block <ddQQ header; Nt1-Nt0 13-byte little-endian
increments; gamma=t0+cumulative_integer*2^-101.

The 58,740 bytes after the declared blocks in zeros_2546000.dat are
quarantined and excluded, not decoded as additional ordinates.
"""
import argparse, gzip, hashlib, json, math, struct
from pathlib import Path
import numpy as np
from scipy.special import digamma, erf, loggamma

EXPECTED_MD5 = {
    "zeros_14.dat": "56cfdb9e133098a294c145118fc33fa7",
    "zeros_5000.dat": "63b2dbc694ea2945cd21e25a61ca83e9",
    "zeros_26000.dat": "7fc16c2ba5ba195e26bdd6fb189d0a36",
    "zeros_236000.dat": "ddfbc9694c23222e3407cb55c10f8477",
    "zeros_446000.dat": "9a9ae274153bf74c5000600e3d3c2934",
    "zeros_2546000.dat": "5642999b13dc52270064a055b1b6b15f",
}
FILES = list(EXPECTED_MD5)
TARGETS = [1000,10000,100000,250000,500000,750000,1000000,
           1132490.658714411,1250000,1500000,2000000,2546000,
           3000000,3500000,4000000,None]
LABELS = ["1k","10k","100k","250k","500k","750k","1m","Odlyzko-end",
          "1.25m","1.5m","2m","2.546m","3m","3.5m","4m","LMFDB-end"]

def hashes(path):
    m,s=hashlib.md5(),hashlib.sha256()
    with open(path,"rb") as f:
        for chunk in iter(lambda:f.read(1<<20),b""):
            m.update(chunk); s.update(chunk)
    return m.hexdigest(),s.hexdigest()

def parse_file(path, allow_trailing=False):
    raw=path.read_bytes()
    B=struct.unpack_from("<Q",raw,0)[0]
    pos=8; nums=[]; vals=[]; blocks=[]
    for _ in range(B):
        t0,t1,N0,N1=struct.unpack_from("<ddQQ",raw,pos)
        header=raw[pos:pos+32]; pos+=32
        count=N1-N0
        if count<0 or pos+13*count>len(raw):
            raise ValueError(f"{path.name}: truncated block payload")
        Z=0
        for j in range(count):
            Z += int.from_bytes(raw[pos:pos+13],"little")
            pos+=13
            vals.append(t0+Z*2.0**-101)
            nums.append(N0+j+1)
        blocks.append((t0,t1,N0,N1,count,header))
    trailing=raw[pos:]
    if trailing and not allow_trailing:
        raise ValueError(f"{path.name}: unexpected {len(trailing)} trailing bytes")
    a=np.asarray(vals,dtype=np.float64)
    n=np.asarray(nums,dtype=np.int64)
    if not np.all(np.isfinite(a)) or not np.all(np.diff(a)>0):
        raise ValueError(f"{path.name}: invalid ordinate ordering")
    for x,y in zip(blocks,blocks[1:]):
        if x[3]!=y[2] or x[1]!=y[0]:
            raise ValueError(f"{path.name}: discontinuous blocks")
    quarantine=None
    if trailing:
        quarantine={"bytes":len(trailing),"sha256":hashlib.sha256(trailing).hexdigest(),
          "header_matches_last_declared_block":trailing[:32]==blocks[-1][5],
          "full_block_duplicate":trailing==raw[pos-(32+13*blocks[-1][4]):pos],
          "included":False}
    return n,a,blocks,quarantine

def von_mangoldt(n):
    x=n; p=2
    while p*p<=x:
        if x%p==0:
            while x%p==0: x//=p
            return math.log(p) if x==1 else 0.0
        p += 1 if p==2 else 2
    return math.log(n)

def sums_at_cutoffs(gamma, ns, cut_counts, chunk=250000):
    out=np.empty((len(cut_counts),len(ns)),dtype=np.complex128)
    cuts=np.asarray(cut_counts,dtype=np.int64)
    for j,n in enumerate(ns):
        total=0j; ci=0; ln=math.log(float(n))
        for start in range(0,len(gamma),chunk):
            end=min(start+chunk,len(gamma))
            z=np.exp(1j*gamma[start:end]*ln)
            cs=np.cumsum(z,dtype=np.complex128)
            while ci<len(cuts) and cuts[ci]<=end:
                k=int(cuts[ci]-start)
                out[ci,j]=total if k==0 else total+cs[k-1]
                ci+=1
            total+=cs[-1]
        if ci!=len(cuts): raise ValueError("cutoff beyond available data")
    return out

def gue_cdf(x):
    return erf(2*x/np.sqrt(np.pi))-(4*x/np.pi)*np.exp(-4*x*x/np.pi)

def spacing_stats(s):
    s=np.asarray(s); q=np.sort(s); n=len(q)
    hi=np.arange(1,n+1,dtype=float)/n; lo=np.arange(n,dtype=float)/n
    fg=gue_cdf(q); fp=1-np.exp(-q)
    pos=np.asarray([.01,.05,.25,.5,.75,.95,.99])*(n-1)
    il=np.floor(pos).astype(int); iu=np.ceil(pos).astype(int); fr=pos-il
    x=s-s.mean()
    return {"count":int(n),"mean":float(s.mean()),"sd":float(s.std()),
      "median":float(np.median(s)),
      "quantiles_1_5_25_50_75_95_99":[float(a+(b-a)*f) for a,b,f in zip(q[il],q[iu],fr)],
      "ks_gue":float(max(np.max(hi-fg),np.max(fg-lo))),
      "ks_poisson":float(max(np.max(hi-fp),np.max(fp-lo))),
      "acf1":float(np.dot(x[:-1],x[1:])/np.dot(x,x))}


def block_features(s, k):
    rows=[]
    for i in range(k):
        lo=i*len(s)//k; hi=(i+1)*len(s)//k
        st=spacing_stats(s[lo:hi])
        rows.append([st["mean"],st["sd"],st["ks_gue"],st["acf1"]])
    return np.asarray(rows,dtype=np.float64)

def block_order_permutation_test(s, k, seed, B=100000):
    # Permute whole contiguous blocks; each block's internal gap order is preserved.
    # This does not preserve dependence between block-level summaries.
    mat=block_features(s,k)
    names=["mean","sd","ks_gue","acf1"]
    x=np.arange(k,dtype=np.float64); xc=x-x.mean(); den=float(np.dot(xc,xc))
    observed=(xc @ (mat-mat.mean(axis=0,keepdims=True)))/den
    rng=np.random.default_rng(seed)
    perm_slopes=np.empty((B,4),dtype=np.float64)
    for start in range(0,B,1000):
        m=min(1000,B-start)
        perms=np.asarray([rng.permutation(k) for _ in range(m)])
        pm=mat[perms]
        perm_slopes[start:start+m]=np.einsum("k,mkf->mf",xc,pm-pm.mean(axis=1,keepdims=True))/den
    scale=perm_slopes.std(axis=0,ddof=1)
    z=np.abs(observed)/scale
    max_null=np.max(np.abs(perm_slopes)/scale,axis=1)
    pmax=(1+int(np.count_nonzero(max_null>=z.max())))/(B+1)
    return {"blocks":k,"permutations":B,"seed":seed,
      "observed_slopes":dict(zip(names,[float(v) for v in observed])),
      "absolute_standardized_slopes":dict(zip(names,[float(v) for v in z])),
      "maxT_corrected_p_within_resolution":float(pmax)}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--data-dir",type=Path,required=True)
    ap.add_argument("--odlyzko",type=Path,required=True)
    ap.add_argument("--output",type=Path,required=True)
    a=ap.parse_args()
    arrays=[]; ords=[]; blocklists=[]; fileinfo={}
    for name in FILES:
        p=a.data_dir/name
        md5,sha=hashes(p)
        if md5!=EXPECTED_MD5[name]: raise ValueError(f"{name}: manifest MD5 mismatch")
        n,g,blocks,q=parse_file(p,allow_trailing=(name=="zeros_2546000.dat"))
        arrays.append(g); ords.append(n); blocklists.append(blocks)
        fileinfo[name]={"bytes":p.stat().st_size,"md5":md5,"sha256":sha,
          "blocks":len(blocks),"ordinates":len(g),"first_ordinal":int(n[0]),
          "last_ordinal":int(n[-1]),"trailing_quarantine":q}
    for i in range(len(arrays)-1):
        if ords[i][-1]+1!=ords[i+1][0] or blocklists[i][-1][1]!=blocklists[i+1][0][0]:
            raise ValueError("shard boundaries are not continuous")
    gamma=np.concatenate(arrays); ordinal=np.concatenate(ords)
    if not np.all(np.diff(ordinal)==1) or not np.all(np.diff(gamma)>0):
        raise ValueError("combined sequence is not strictly continuous")

    with gzip.open(a.odlyzko,"rt") as f:
        od=np.asarray([float(x.strip()) for x in f if x.strip()])
    if len(od)!=2001052 or not np.all(np.diff(od)>0):
        raise ValueError("Odlyzko count/order check failed")
    delta=np.abs(gamma[:len(od)]-od)

    counts=[len(gamma) if t is None else int(np.searchsorted(gamma,t,side="right")) for t in TARGETS]
    Ts=[float(gamma[c-1]) for c in counts]
    ns=np.arange(2,101); lam=np.asarray([von_mangoldt(int(n)) for n in ns])
    sums=sums_at_cutoffs(gamma,ns,counts)
    pp=lam>0; non=~pp; landau=[]
    for i,(label,T,c) in enumerate(zip(LABELS,Ts,counts)):
        S=np.sqrt(ns)*sums[i]; M=-(T/(2*np.pi))*lam
        rem=np.abs(S-M); rel=rem[pp]/np.abs(M[pp])
        landau.append({"label":label,"T":T,"count":c,
          "mean_relative_error_percent":float(rel.mean()*100),
          "median_relative_error_percent":float(np.median(rel)*100),
          "max_relative_error_percent":float(rel.max()*100),
          "mean_absolute_prime_power_remainder":float(rem[pp].mean()),
          "mean_non_prime_power_abs_sum":float(np.abs(S[non]).mean()),
          "max_non_prime_power_abs_sum":float(np.abs(S[non]).max())})

    gaps=np.diff(gamma); mid=(gamma[1:]+gamma[:-1])/2
    s0=gaps*np.log(mid/(2*np.pi))/(2*np.pi)
    theta_p=.5*np.real(digamma(.25+.5j*mid))-.5*np.log(np.pi)
    s1=gaps*theta_p/np.pi
    theta=np.imag(loggamma(.25+.5j*gamma))-.5*gamma*np.log(np.pi)
    s2=np.diff(theta)/np.pi
    segments={}
    for name,lo,hi in [("first_2m",0,2001052),("2m_to_4.826m",2001052,4826908),
                       ("4.826m_to_9.253m",4826908,len(gamma))]:
        segments[name]=spacing_stats(s0[lo:hi-1])
    blocks=[]
    for i in range(20):
        lo=i*len(s0)//20; hi=(i+1)*len(s0)//20
        v=s0[lo:hi]; x=v-v.mean(); st=spacing_stats(v)
        blocks.append({"block":i+1,"height_start":float(gamma[lo]),
          "height_end":float(gamma[hi]),"count":len(v),"mean":float(v.mean()),
          "sd":float(v.std()),"ks_gue":st["ks_gue"],"acf1":float(np.dot(x[:-1],x[1:])/np.dot(x,x))})
    block_permutation={str(k):block_order_permutation_test(s0,k,20261227+k) for k in (10,20,40)}
    x=s0-s0.mean(); den=float(np.dot(x,x))
    acf=[float(np.dot(x[:-k],x[k:])/den) for k in range(1,21)]
    result={"experiment":"RH-76","files":fileinfo,
      "combined_lmfdb":{"ordinates":len(gamma),"first_ordinal":int(ordinal[0]),
        "last_ordinal":int(ordinal[-1]),"first_ordinate":float(gamma[0]),
        "last_ordinate":float(gamma[-1]),"declared_blocks":sum(map(len,blocklists))},
      "odlyzko_overlap":{"count":len(od),"max_abs_difference":float(delta.max()),
        "mean_abs_difference":float(delta.mean()),"median_abs_difference":float(np.median(delta)),
        "within_1e-9":int((delta<=1e-9).sum()),"within_2e-9":int((delta<=2e-9).sum()),
        "within_4e-9":int((delta<=4e-9).sum())},
      "landau_finite_T":landau,
      "spacing_global":{"leading_density":spacing_stats(s0),
        "local_theta_derivative":spacing_stats(s1),"integrated_theta":spacing_stats(s2)},
      "spacing_segments":segments,"twenty_equal_count_blocks":blocks,
      "lag_autocorrelation_lags_1_to_20":acf,
      "limits":["KS distances are descriptive, not iid p-values.",
        "Landau ordinate sums assume rho=1/2+i*gamma and are RH-conditioned.",
        "Ordinate agreement does not exclude off-critical-line zeros.",
        "The block trend is exploratory, not a derived Ω-specific prediction."]}
    a.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(json.dumps({"output":str(a.output),"ordinates":len(gamma),
      "overlap":result["odlyzko_overlap"],"final_landau":landau[-1]},indent=2))

if __name__=="__main__":
    main()

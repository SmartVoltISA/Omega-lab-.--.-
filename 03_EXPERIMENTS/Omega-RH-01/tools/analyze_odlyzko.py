#!/usr/bin/env python3
"""Reproducible analysis of Andrew Odlyzko's first 2,001,052 zeta zeros."""
import argparse, gzip, hashlib, json, math, re, statistics, urllib.request
from pathlib import Path

URL = "https://www-users.cse.umn.edu/~odlyzko/zeta_tables/zeros6.gz"
EXPECTED = 2_001_052
FLOAT = re.compile(r"^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$")

def load_values(path):
    op = gzip.open if str(path).endswith(".gz") else open
    out = []
    with op(path, "rt", encoding="ascii", errors="replace") as f:
        for line in f:
            fields = line.strip().replace(",", " ").split()
            if fields and all(FLOAT.match(v) for v in fields):
                out.extend(float(v) for v in fields)
    if not out:
        raise ValueError("No numeric ordinates found; inspect source format.")
    return out

def gue_cdf(x):
    return math.erf(2*x/math.sqrt(math.pi)) - 4*x/math.pi*math.exp(-4*x*x/math.pi)

def ks_distance(values, cdf):
    a = sorted(values); n = len(a); d = 0.0
    for i, x in enumerate(a, 1):
        f = cdf(x)
        d = max(d, abs(i/n-f), abs((i-1)/n-f))
    return d

def acf(x, max_lag=20):
    n=len(x); m=statistics.fmean(x); v=sum((z-m)**2 for z in x)/n
    return [sum((x[i]-m)*(x[i+k]-m) for i in range(n-k))/(n-k)/v
            for k in range(1,max_lag+1)] if v else []

def rayleigh(phases):
    n=len(phases); c=sum(math.cos(x) for x in phases)/n
    s=sum(math.sin(x) for x in phases)/n; z=n*(c*c+s*s)
    p=math.exp(-z)*(1+(2*z-z*z)/(4*n)
      -(24*z-132*z*z+76*z**3-9*z**4)/(288*n*n))
    return {"resultant_length": math.sqrt(c*c+s*s),
            "rayleigh_p_approx": max(0.0,min(1.0,p))}

def analyze(g, require_full=True):
    if require_full and len(g)!=EXPECTED: raise ValueError(f"Expected {EXPECTED}, got {len(g)}")
    if len(g)<3: raise ValueError("At least three ordinates are required")
    if any(not math.isfinite(x) or x<=0 for x in g): raise ValueError("Invalid ordinate")
    if any(g[i]>=g[i+1] for i in range(len(g)-1)): raise ValueError("Not strictly increasing")
    gaps=[g[i+1]-g[i] for i in range(len(g)-1)]
    s=[d*math.log(((g[i]+g[i+1])/2)/(2*math.pi))/(2*math.pi) for i,d in enumerate(gaps)]
    ordered=sorted(s); n=len(s)
    qs={str(q):ordered[min(n-1,int(q*(n-1)))] for q in (.01,.05,.25,.5,.75,.95,.99)}
    blocks=[]
    for b in range(20):
        lo,hi=b*n//20,(b+1)*n//20; a=s[lo:hi]
        blocks.append({"block":b+1,"gap_range":[lo+1,hi],"count":len(a),
          "mean":statistics.fmean(a),"sd":statistics.pstdev(a),
          "ks_gue_wigner":ks_distance(a,gue_cdf),
          "ks_poisson":ks_distance(a,lambda x:1-math.exp(-x))})
    sample=g[::100]; phases={}
    for p in (2,3,5,7,11,13,17,19):
        phases[str(p)]=rayleigh([math.remainder(t*math.log(p),2*math.pi) for t in sample])
    return {"dataset":"Odlyzko zeros6","ordinate_count":len(g),"gap_count":n,
      "ordinate_range":[g[0],g[-1]],
      "unfolding":"gap * log(midpoint/(2*pi))/(2*pi), leading Riemann-von Mangoldt density",
      "spacing":{"mean":statistics.fmean(s),"population_sd":statistics.pstdev(s),
        "min":min(s),"max":max(s),"quantiles":qs,
        "ks_gue_wigner":ks_distance(s,gue_cdf),
        "ks_poisson":ks_distance(s,lambda x:1-math.exp(-x)),
        "autocorrelation_lags_1_to_20":acf(s)},
      "blocks":blocks,
      "exploratory_prime_phase_uniformity":{"stride":100,"sample_count":len(sample),
        "definition":"gamma_n * log(p) mod 2*pi","results":phases,
        "warning":"Exploratory only; multiple testing and dependence require controls."}}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--input",type=Path)
    ap.add_argument("--download",action="store_true")
    ap.add_argument("--output",type=Path,default=Path("odlyzko_zeros6_analysis.json"))
    ap.add_argument("--allow-subset",action="store_true",help="Allow a smaller local test file")
    a=ap.parse_args(); path=a.input or Path("zeros6.gz")
    if a.download: urllib.request.urlretrieve(URL,path)
    if not path.exists(): raise SystemExit("Dataset missing. Use --download or --input.")
    raw=path.read_bytes(); result=analyze(load_values(path), require_full=not a.allow_subset)
    result.update({"source_url":URL,"file_sha256":hashlib.sha256(raw).hexdigest(),
                   "file_size_bytes":len(raw)})
    a.output.write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps({"output":str(a.output),"count":result["ordinate_count"],
      "mean":result["spacing"]["mean"],"sd":result["spacing"]["population_sd"],
      "ks_gue":result["spacing"]["ks_gue_wigner"],"ks_poisson":result["spacing"]["ks_poisson"],
      "sha256":result["file_sha256"]},indent=2))
if __name__=="__main__": main()

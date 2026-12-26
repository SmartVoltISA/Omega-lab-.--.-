#!/usr/bin/env python3
"""Finite-T Landau formula audit on Odlyzko zeros6 ordinates.

Requires Python 3.10+ and NumPy. The ordinate-only sum uses rho=1/2+i*gamma,
so comparison with Landau's formula is RH-conditioned, not an RH proof.
"""
import argparse, gzip, hashlib, json, math
from pathlib import Path
import numpy as np

def von_mangoldt(n):
    x=n; p=None; d=2
    while d*d<=x:
        if x%d==0:
            if p is not None: return 0.0
            p=d
            while x%d==0: x//=d
        d += 1 if d==2 else 2
    if x>1:
        if p is not None: return 0.0
        p=x
    return math.log(p) if p else 0.0

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--input",type=Path,required=True)
    ap.add_argument("--n-max",type=int,default=100)
    ap.add_argument("--output",type=Path,default=Path("landau_finite_t_audit.json"))
    a=ap.parse_args()
    raw=a.input.read_bytes()
    with gzip.open(a.input,"rt",encoding="ascii") as f:
        gamma=np.loadtxt(f,dtype=np.float64)
    if gamma.ndim!=1 or not np.isfinite(gamma).all() or np.any(gamma<=0) or np.any(np.diff(gamma)<=0):
        raise ValueError("Input ordinates must be finite, positive, one-dimensional and strictly increasing")
    ns=list(range(2,a.n_max+1)); lambdas=[von_mangoldt(n) for n in ns]
    requested=[1e3,1e4,1e5,2.5e5,5e5,7.5e5,1e6,float(gamma[-1])]
    results=[]
    for req in requested:
        k=int(np.searchsorted(gamma,req,side="right")); T=float(gamma[k-1])
        pp_rel=[]; pp_res=[]; non_abs=[]; detail=[]
        for n,lam in zip(ns,lambdas):
            # Sum in NumPy complex128; independent C++ long-double check is provided separately.
            S=math.sqrt(n)*np.exp(1j*math.log(n)*gamma[:k]).sum(dtype=np.complex128)
            main=-T/(2*math.pi)*lam
            residual=abs(S-main)
            if lam:
                pp_rel.append(residual/abs(main)); pp_res.append(residual)
            else:
                non_abs.append(abs(S))
            if n in (2,3,4,5,6,7,10,30,64,100):
                detail.append({"n":n,"lambda":lam,"sum_real":float(S.real),
                    "sum_imag":float(S.imag),"main_term":main,
                    "absolute_remainder":float(residual),
                    "relative_remainder":float(residual/abs(main)) if main else None})
        results.append({
            "requested_T":req,"actual_cutoff_T":T,"zero_count":k,
            "prime_power_count":len(pp_rel),"other_integer_count":len(non_abs),
            "prime_power_mean_relative_remainder":float(np.mean(pp_rel)),
            "prime_power_median_relative_remainder":float(np.median(pp_rel)),
            "prime_power_max_relative_remainder":float(max(pp_rel)),
            "prime_power_mean_absolute_remainder":float(np.mean(pp_res)),
            "prime_power_mean_absolute_remainder_over_logT":float(np.mean(pp_res)/math.log(T)),
            "non_prime_power_mean_abs_sum":float(np.mean(non_abs)),
            "non_prime_power_max_abs_sum":float(max(non_abs)),
            "selected_n":detail})
    out={"dataset":"Odlyzko zeros6","ordinate_count":len(gamma),
         "first_ordinate":float(gamma[0]),"last_ordinate":float(gamma[-1]),
         "compressed_bytes":len(raw),"compressed_sha256":hashlib.sha256(raw).hexdigest(),
         "formula":"sum_{0<gamma<=T} n^(1/2+i*gamma) = -T/(2*pi)*Lambda(n) + O(log T), conditional ordinate-only form",
         "caveat":"Using n^(1/2+i*gamma) assumes beta=1/2 for the zeros represented. This is not an RH proof.",
         "cutoffs":results}
    a.output.write_text(json.dumps(out,indent=2),encoding="utf-8")
    print(json.dumps([{k:v for k,v in r.items() if k!="selected_n"} for r in results],indent=2))
if __name__=="__main__": main()

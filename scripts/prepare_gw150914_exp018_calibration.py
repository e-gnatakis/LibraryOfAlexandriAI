"""Exact finite-population sampling helpers for EXP-018."""
from __future__ import annotations
import math
def hypergeometric_cdf(x,N,K,n):
    if not(0<=K<=N and 0<=n<=N):raise ValueError("invalid hypergeometric parameters")
    if x<0:return 0.0
    if x>=n:return 1.0
    lo=max(0,n-(N-K));hi=min(x,n,K)
    if hi<lo:return 0.0
    return sum(math.comb(K,j)*math.comb(N-K,n-j) for j in range(lo,hi+1))/math.comb(N,n)
def hypergeometric_sf_ge(x,N,K,n):
    if not(0<=K<=N and 0<=n<=N):raise ValueError("invalid hypergeometric parameters")
    if x<=0:return 1.0
    if x>n or x>K:return 0.0
    lo=max(x,n-(N-K));hi=min(n,K)
    if lo>hi:return 0.0
    return sum(math.comb(K,j)*math.comb(N-K,n-j) for j in range(lo,hi+1))/math.comb(N,n)
def exact_hypergeometric_interval(N,n,x,confidence=0.95):
    if not(all(isinstance(v,int) for v in (N,n,x)) and 1<=N and 1<=n<=N and 0<=x<=n):raise ValueError("invalid finite-population counts")
    if not 0<confidence<1:raise ValueError("confidence must be between zero and one")
    tail=(1-confidence)/2
    lows=[K for K in range(N+1) if hypergeometric_sf_ge(x,N,K,n)>=tail]
    highs=[K for K in range(N+1) if hypergeometric_cdf(x,N,K,n)>=tail]
    lo=min(lows) if lows else 0;hi=max(highs) if highs else N
    return {"method":"equal_tail_exact_hypergeometric_inversion","sampling_design":"simple_random_sample_without_replacement",
      "confidence_level":confidence,"population_size":N,"sample_size":n,"observed_sample_successes":x,
      "estimated_population_successes":N*x/n,"sample_proportion":x/n,"population_successes_interval":[lo,hi],
      "population_proportion_interval":[lo/N,hi/N],"iid_assumption":False}
def one_sided_exact_upper(N,n,x,confidence=0.95):
    alpha=1-confidence;candidates=[K for K in range(N+1) if hypergeometric_cdf(x,N,K,n)>=alpha]
    upper=max(candidates) if candidates else 0
    return {"method":"one_sided_exact_hypergeometric_inversion","confidence_level":confidence,
      "population_successes_upper":upper,"population_proportion_upper":upper/N,"iid_assumption":False}
def summarize(values):
    if not values:raise ValueError("cannot summarize empty values")
    a=sorted(float(v) for v in values)
    if not all(math.isfinite(v) for v in a):raise ValueError("values must be finite")
    def q(p):
        pos=(len(a)-1)*p;lo=math.floor(pos);hi=math.ceil(pos)
        return a[lo] if lo==hi else a[lo]*(1-(pos-lo))+a[hi]*(pos-lo)
    return {"count":len(a),"minimum":a[0],"q25":q(.25),"median":q(.5),"q75":q(.75),"p95":q(.95),"maximum":a[-1]}

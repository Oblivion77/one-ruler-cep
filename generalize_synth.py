#!/usr/bin/env python3
"""
Generalization-of-PRINCIPLE test: 240 fresh synthetic cause-effect pairs with DIVERSE
mechanisms & noise types (none tuned on). Frozen champion: bz2, delta, 256-level, a-priori
sign (cause = makes effect smoother). High statistical power test that the sorted-conditional
compression rule recovers direction in general, not just on Tuebingen.
"""
import os, bz2
import numpy as np
from math import comb
BZ=lambda b: len(bz2.compress(b,9))
def qlin(x,levels=256):
    x=np.asarray(x,float); lo,hi=np.nanmin(x),np.nanmax(x)
    if hi-lo<1e-12: return np.zeros(len(x),np.uint8)
    return np.clip(((x-lo)/(hi-lo)*(levels-1)).round(),0,levels-1).astype(np.uint8)
def dc(q): return BZ(np.diff(q.astype(np.int16)).astype(np.int8).tobytes())
def sc(key,val): return BZ(np.diff(val[np.argsort(key,kind="mergesort")].astype(np.int16)).astype(np.int8).tobytes())
def signal(x,y):
    qx,qy=qlin(x),qlin(y); bx,by=dc(qx),dc(qy)
    return sc(qy,qx)/max(bx,1) - sc(qx,qy)/max(by,1)   # >0 => x->y

rng=np.random.default_rng(2025)
def cause_dist(n):
    k=rng.integers(0,4)
    if k==0: return rng.standard_normal(n)
    if k==1: return rng.uniform(-2,2,n)
    if k==2: return rng.standard_t(3,n)            # heavy tail
    return np.concatenate([rng.normal(-2,0.6,n//2),rng.normal(2,0.6,n-n//2)])  # bimodal
def mech(x):
    k=rng.integers(0,7)
    if k==0: return x**3
    if k==1: return np.tanh(2*x)
    if k==2: return np.sin(2.0*x)                  # non-monotone (many-to-one)
    if k==3: return np.exp(0.7*x)
    if k==4: return np.sign(x)*np.abs(x)**1.5
    if k==5: return np.log1p(np.abs(x))*np.sign(x)
    return np.where(x>0, x, 0.3*x)                 # piecewise
def noise(n,scale):
    k=rng.integers(0,3)
    if k==0: return rng.standard_normal(n)*scale
    if k==1: return rng.uniform(-1,1,n)*scale
    return rng.standard_t(3,n)*scale

NP=240; correct=0; S=[]
for _ in range(NP):
    n=rng.integers(300,1500)
    x=cause_dist(n)
    f=mech(x); f=(f-f.mean())/(f.std()+1e-9)
    nl=rng.uniform(0.1,0.6)
    y=f+noise(n,nl)
    # randomly relabel which is "x" to avoid positional bias; track truth
    if rng.random()<0.5:
        s=signal(x,y); truth_pos = s>0   # x is cause -> expect s>0
    else:
        s=signal(y,x); truth_pos = s<0   # now y(cause) is 2nd arg -> expect s<0
    correct+= truth_pos; S.append(abs(s))
acc=correct/NP
pval=sum(comb(NP,i) for i in range(int(correct),NP+1))/2**NP
print(f"SYNTHETIC diverse-mechanism generalization (frozen bz2 method, a-priori sign):")
print(f"  pairs={NP}  accuracy={acc*100:.1f}%  correct={correct}/{NP}  p~{pval:.1e}  (chance 50%)")
# confidence curve
S=np.array(S)
print(f"  median |signal|={np.median(S):.3f}")

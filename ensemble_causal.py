#!/usr/bin/env python3
"""
ARROW-LAB causal — multi-scale compression ENSEMBLE on Tuebingen pairs.
Same sorted-conditional idea, but average the SIGNED, normalized signal over a fixed
recipe (no label fitting): compressors {bz2, lzma}, quantization levels {16,64,256},
response codes {delta, raw-sorted}. A-priori sign (cause = makes the other smoother).
Reports a-priori accuracy + accuracy-at-coverage (abstain on low confidence) + OOS.
"""
import os, lzma, bz2, json
import numpy as np
from math import comb
HERE=os.path.dirname(os.path.abspath(__file__)); TUE=os.path.join(HERE,"tuebingen")
LZ=lambda b: len(lzma.compress(b,preset=6))
BZ=lambda b: len(bz2.compress(b,9))
def qlin(x,levels):
    x=np.asarray(x,float); lo,hi=np.nanmin(x),np.nanmax(x)
    if hi-lo<1e-12: return np.zeros(len(x),np.uint8)
    return np.clip(((x-lo)/(hi-lo)*(levels-1)).round(),0,levels-1).astype(np.uint8)
def codes(comp,key,val):
    o=np.argsort(key,kind="mergesort"); vs=val[o]
    delta=comp(np.diff(vs.astype(np.int16)).astype(np.int8).tobytes())
    raw=comp(vs.tobytes())
    return delta,raw
def pair_signal(x,y):
    """positive => x causes y. averaged over recipe, each term normalized to [-1,1]-ish."""
    terms=[]
    for comp in (BZ,LZ):
        for L in (16,64,256):
            qx,qy=qlin(x,L),qlin(y,L)
            for which in (0,1):  # 0=delta,1=raw
                cyx=codes(comp,qx,qy)[which]   # code Y sorted by X (small if x->y)
                cxy=codes(comp,qy,qx)[which]   # code X sorted by Y
                # base = unconditional code of each response (original order)
                by=codes(comp,np.arange(len(qy)),qy)[which]
                bx=codes(comp,np.arange(len(qx)),qx)[which]
                t=(cxy/max(bx,1))-(cyx/max(by,1))   # >0 => y more compressible given x
                terms.append(np.tanh(t))
    return float(np.mean(terms))
def load_meta():
    r=[]
    for ln in open(os.path.join(TUE,"pairmeta.txt")):
        p=ln.split()
        if len(p)>=6: r.append((p[0],int(float(p[1])),int(float(p[2])),int(float(p[3])),int(float(p[4])),float(p[5])))
    return r
S=[];W=[]
for pid,c0,c1,e0,e1,w in load_meta():
    if c0!=c1 or e0!=e1: continue
    try: d=np.loadtxt(os.path.join(TUE,f"pair{pid}.txt"))
    except: continue
    if d.ndim!=2 or d.shape[1]<max(c0,e0): continue
    x,y=d[:,c0-1],d[:,e0-1]
    if len(x)<50: continue
    if len(x)>6000:
        idx=np.linspace(0,len(x)-1,6000).astype(int); x,y=x[idx],y[idx]
    S.append(pair_signal(x,y)); W.append(w)
S=np.array(S);W=np.array(W);N=len(S)
wacc=lambda m: float(np.sum(W*m)/np.sum(W))
ap=wacc(S>0)
k=int(round(ap*N));pval=sum(comb(N,i) for i in range(k,N+1))/2**N
rng=np.random.default_rng(5);accs=[]
for _ in range(200):
    perm=rng.permutation(N);h=N//2;tr,te=perm[:h],perm[h:]
    sign=1.0 if np.sum(W[tr]*(S[tr]>0))>=np.sum(W[tr]*(S[tr]<0)) else -1.0
    accs.append(np.sum(W[te]*((sign*S[te])>0))/np.sum(W[te]))
oos=float(np.mean(accs))
print(f"ENSEMBLE  N={N}  ties={int(np.sum(S==0))}")
print(f"  a-priori weighted acc = {ap*100:.1f}%   p~{pval:.1e}   OOS(split-half 200x)={oos*100:.1f}%")
print(f"  accuracy @ coverage (abstain on low |signal|):")
idx=np.argsort(-np.abs(S))
for cov in (0.3,0.5,0.7,0.9,1.0):
    kk=max(1,int(cov*N));sub=idx[:kk]
    acc=np.sum(W[sub]*(S[sub]>0))/np.sum(W[sub])
    print(f"     cover {int(cov*100):3d}% ({kk:3d} pairs): {acc*100:.1f}%")
print("  reference: published model-based ~63-80%; chance=50%")
json.dump({"N":N,"apriori":ap,"oos":oos,"pval":pval},open(os.path.join(HERE,"ENSEMBLE_RESULT.json"),"w"),indent=2)

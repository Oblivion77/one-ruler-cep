#!/usr/bin/env python3
"""
GENERALIZATION test: frozen Tuebingen champion (bz2, delta, 256-level, a-priori sign)
applied to the SACHS protein-signaling network (Sachs et al. Science 2005) —
11 phospho-proteins, ~7800 single cells, KNOWN biological causal DAG. Different domain
entirely. We orient each of the 17 consensus edges using ONLY compression and check
against the ground-truth direction. No retuning, no fitting.
"""
import os, bz2
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
BZ=lambda b: len(bz2.compress(b,9))
def qlin(x,levels=256):
    x=np.asarray(x,float); lo,hi=np.nanmin(x),np.nanmax(x)
    if hi-lo<1e-12: return np.zeros(len(x),np.uint8)
    return np.clip(((x-lo)/(hi-lo)*(levels-1)).round(),0,levels-1).astype(np.uint8)
def dc(q): return BZ(np.diff(q.astype(np.int16)).astype(np.int8).tobytes())
def sc(key,val): return BZ(np.diff(val[np.argsort(key,kind="mergesort")].astype(np.int16)).astype(np.int8).tobytes())
def signal(x,y):
    qx,qy=qlin(x),qlin(y); bx,by=dc(qx),dc(qy)
    return sc(qy,qx)/max(bx,1) - sc(qx,qy)/max(by,1)   # >0 => x causes y

# load
path=os.path.join(HERE,"sachs","cyto_full_data.csv")
hdr=open(path).readline().strip().split(",")
data=np.genfromtxt(path,delimiter=",",skip_header=1)
col={n:i for i,n in enumerate(hdr)}
# drop rows with any nan
mask=~np.isnan(data).any(axis=1); data=data[mask]
print(f"loaded sachs: {data.shape[0]} cells, {data.shape[1]} proteins: {hdr}")

# canonical 17-edge consensus DAG (cause -> effect), Sachs 2005
EDGES=[("praf","pmek"),("pmek","p44/42"),("plcg","PIP2"),("plcg","PIP3"),
       ("PIP3","PIP2"),("p44/42","pakts473"),("PKA","p44/42"),("PKA","pakts473"),
       ("PKA","praf"),("PKA","pmek"),("PKA","pjnk"),("PKA","P38"),
       ("PKC","pjnk"),("PKC","P38"),("PKC","praf"),("PKC","pmek"),("PKC","PKA")]

correct=0; rows=[]
for u,v in EDGES:
    if u not in col or v not in col:
        print("  missing col:",u,v); continue
    x=data[:,col[u]]; y=data[:,col[v]]
    s=signal(x,y)
    ok=s>0   # predict u->v when s>0
    correct+=ok
    rows.append((u,v,s,ok))
n=len(rows)
from math import comb
pval=sum(comb(n,i) for i in range(correct,n+1))/2**n
print(f"\nSACHS edge orientation (frozen bz2 method, a-priori sign):")
for u,v,s,ok in rows:
    print(f"   {u:9s} -> {v:9s}   s={s:+.3f}   {'OK' if ok else 'X'}")
print(f"\n  correct: {correct}/{n} = {correct/n*100:.1f}%   (chance 50%)   p~{pval:.2e}")
print(f"  reference: published methods orient Sachs edges ~55-70%; this is a DIFFERENT domain than Tuebingen")

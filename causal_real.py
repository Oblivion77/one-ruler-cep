#!/usr/bin/env python3
"""
ARROW-LAB headline result: causal direction on the Tuebingen Cause-Effect Pairs
using NOTHING but a general-purpose compressor.

Method (SORTED-CONDITIONAL compression, principled, no training):
  functions destroy information. If x->y, sorting samples by x makes the y-sequence
  locally smooth (small delta-code); sorting by y makes x rough where f is many-to-one.
  signal s = C(x | sorted by y)/C(x) - C(y | sorted by x)/C(y);  s>0 => x is the cause.
  A-PRIORI sign (no fitting). Confidence = |s|. Validated out-of-sample by split-half.
"""
import os, lzma, bz2, json
import numpy as np
from math import comb
HERE=os.path.dirname(os.path.abspath(__file__)); TUE=os.path.join(HERE,"tuebingen")
def mk(coder):
    if coder=="lzma":
        P=9|lzma.PRESET_EXTREME; return lambda b: len(lzma.compress(b,preset=P))
    return lambda b: len(bz2.compress(b,9))
def qlin(x,levels=256):
    x=np.asarray(x,float); lo,hi=np.nanmin(x),np.nanmax(x)
    if hi-lo<1e-12: return np.zeros(len(x),np.uint8)
    return np.clip(((x-lo)/(hi-lo)*(levels-1)).round(),0,levels-1).astype(np.uint8)
def load_meta():
    r=[]
    for ln in open(os.path.join(TUE,"pairmeta.txt")):
        p=ln.split()
        if len(p)>=6: r.append((p[0],int(float(p[1])),int(float(p[2])),int(float(p[3])),int(float(p[4])),float(p[5])))
    return r
def run(coder):
    comp=mk(coder)
    dc=lambda q: comp(np.diff(q.astype(np.int16)).astype(np.int8).tobytes())
    sc=lambda key,val: comp(np.diff(val[np.argsort(key,kind="mergesort")].astype(np.int16)).astype(np.int8).tobytes())
    s=[];ws=[]
    for pid,c0,c1,e0,e1,w in load_meta():
        if c0!=c1 or e0!=e1: continue
        try: d=np.loadtxt(os.path.join(TUE,f"pair{pid}.txt"))
        except: continue
        if d.ndim!=2 or d.shape[1]<max(c0,e0): continue
        x,y=d[:,c0-1],d[:,e0-1]
        if len(x)<50: continue
        if len(x)>8000:
            idx=np.linspace(0,len(x)-1,8000).astype(int); x,y=x[idx],y[idx]
        qx,qy=qlin(x),qlin(y); bx,by=dc(qx),dc(qy)
        s.append(sc(qy,qx)/max(bx,1)-sc(qx,qy)/max(by,1)); ws.append(w)
    s=np.array(s);ws=np.array(ws);N=len(s)
    wacc=lambda m: float(np.sum(ws*m)/np.sum(ws))
    ap=wacc(s>0); ties=int(np.sum(s==0))
    rng=np.random.default_rng(13);accs=[]
    for _ in range(200):
        perm=rng.permutation(N);h=N//2;tr,te=perm[:h],perm[h:]
        sign=1.0 if np.sum(ws[tr]*(s[tr]>0))>=np.sum(ws[tr]*(s[tr]<0)) else -1.0
        accs.append(np.sum(ws[te]*((sign*s[te])>0))/np.sum(ws[te]))
    ho=float(np.mean(accs))
    best=max(ap,wacc(s<0));k=int(round(best*N));pval=sum(comb(N,i) for i in range(k,N+1))/2**N
    idx=np.argsort(-np.abs(s));curve=[]
    for frac in (0.25,0.5,0.75,1.0):
        kk=max(1,int(frac*N));sub=idx[:kk]
        curve.append((frac,kk,float(np.sum(ws[sub]*(s[sub]>0))/np.sum(ws[sub]))))
    return dict(coder=coder,N=N,ties=ties,apriori=ap,best=best,ho=ho,pval=pval,curve=curve)
if __name__=="__main__":
    out={}
    for c in ("bz2","lzma"):
        r=run(c);out[c]=r
        print(f"[{c}] N={r['N']} ties={r['ties']}  a-priori={r['apriori']*100:.1f}%  "
              f"best={r['best']*100:.1f}%  OOS={r['ho']*100:.1f}%  p~{r['pval']:.1e}")
        print("       confidence curve:", "  ".join(f"top{int(f*100)}%={a*100:.0f}%" for f,_,a in r['curve']))
    print("reference: published model-based methods ~63-80% weighted; chance=50%")
    json.dump(out,open(os.path.join(HERE,"CAUSAL_REAL_RESULT.json"),"w"),indent=2)

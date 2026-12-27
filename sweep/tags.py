# what was pressed around every press: ZPS on the same frame, digital then Z, Z then digital, digital only, light only. gap = frames apart, A = whether A was already held. Needs btns_*.pkl from buttons.py, writes tags.pkl
import pickle, numpy as np, pandas as pd, collections
from rule import *
from likely import *
BT={}
for p in range(4): BT.update(pickle.load(open(f"btns_{p}.pkl","rb")))
Aa,Zz,LR=0x100,0x10,0x60
def look(k):
    w=BT.get(k)
    if not w or w[8] is None: return None
    g=[x if x else (0,0,0) for x in w]; e=lambda u,m:bool(g[u][0]&m) and not g[u-1][0]&m
    dig=[u-8 for u in range(1,17) if e(u,LR)]; z=[u-8 for u in range(1,17) if e(u,Zz)]; a=[bool(x[0]&Aa) for x in g]; return g,dig,z,a
def tag(r):
    q=look((r.f,int(r.i),int(r.n)))
    if q is None: return "?",0,0
    g,dig,z,a=q; zn=bool(g[8][0]&Zz)
    if r.press in("digital","zps","held"):
        if zn: return "same frame",0,int(a[7])
        k=[u for u in z if 1<=u<=6]
        return ("digital, then Z",k[0],int(a[8+k[0]-1])) if k else ("digital only",0,int(a[7]))
    k=[u for u in dig if 1<=u<=6]
    if zn: return ("Z, then digital",k[0],int(a[7])) if k else ("Z only",0,int(a[7]))
    k2=[u for u in z if 1<=u<=6]; return ("light, then digital",k[0],int(a[7])) if k else ("light only",0,int(a[7]))
if __name__=="__main__":
    d=load(); d["t"]=d.tb.where(d.tb.notna(),d.j); d=d[(d.up==1)&(d.t>=LO)&(d.t<HI)&(d.press!="buf")].copy(); x=[tag(r) for r in d.itertuples()]; d["tag"],d["gap"],d["A"]=zip(*x); d.to_pickle("tags.pkl"); print(d.groupby(["tag","press"]).size().unstack(fill_value=0).to_string())

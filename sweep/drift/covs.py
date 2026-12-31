# puts the parts of cov.py together as cov.npz, and compares every press at its real timing with what happened in the match
import os; HOME=os.environ.get("PS_HOME",".")
import json,base64,numpy as np,collections as C,pandas as pd,zlib
O=[r for i in range(3) for r in json.load(open(f"cov_{i}.json"))]; print(len(O),C.Counter(r[1] for r in O)); R=sorted([r for r in O if not r[1]],key=lambda r:r[0]); n=len(R)
u=lambda s,t: np.frombuffer(base64.b64decode(s),t)
p=np.array([u(r[2],np.uint8) for r in R]).reshape(n,4,4,49); m=np.array([u(r[3],np.uint16) for r in R]).reshape(n,4,4,49); hit=np.array([u(r[4],np.uint8) for r in R]); X=np.array([[u(x,np.float32) for x in r[5]] for r in R])
ix=np.array([r[0] for r in R]); P0=np.array([r[6] for r in R]); gap=np.array([r[7] for r in R]); own=np.array([r[8] for r in R]); who=np.array([r[9] for r in R]); kind=np.array([r[10] for r in R]); v=np.array([r[11] or 0 for r in R]); typ=np.array([r[12] for r in R]); j=np.array([r[13] for r in R]); f0=np.array([r[14] for r in R]); gv=np.array([r[15] for r in R]); s0=np.array([r[16] for r in R]); face=np.array([r[17] for r in R])
np.savez_compressed("cov.npz",p=p,m=m,hit=hit,X=X,ix=ix,P0=P0,gap=gap,own=own,who=who,kind=kind,v=v,typ=typ,j=j,f0=f0,gv=gv,s0=s0,face=face)
q=np.where(kind=="digital",0,np.where(kind=="zps",1,np.where((kind=="adt")&(v==49),2,np.where((kind=="adt")&(v==94),3,-1)))); ok=q>=0; a=np.arange(n)
pp=p[a,3,np.maximum(q,0),own]; mm=m[a,3,np.maximum(q,0),own].astype(int); d=P0-pp; on=(pp>0)&(d>=0)&(d<16)&((mm>>np.clip(d,0,15))&1>0); real=typ=="reflected"
print("kinds",C.Counter(kind)); print("agree with the match:",(on==real)[ok].sum(),"of",ok.sum()); 
for t in ("digital","zps","adt"): k=ok&(kind==t); print("  ",t,(on==real)[k].sum(),"of",k.sum())
bad=ok&(on!=real); print(C.Counter(zip(typ[bad],on[bad])),"X nan at own",np.isnan(X[a,3,own]).sum()); print([(int(i),w,t,int(jj)) for i,w,t,jj in zip(ix[bad],who[bad],typ[bad],j[bad])][:20])
ok_=~np.isnan(X); print("valid timings per drift",[C.Counter(ok_[:,w].sum(1)).most_common(4) for w in range(4)]); print("start frame range",p[p>0].min(),p.max(),"mask max",m.max(),"distinct masks",len(np.unique(m))); print("gap",np.percentile(gap,[0,1,5,25,50,75,95,99,100]).round(1))
import csv
D=pd.read_csv(os.path.join(HOME,r"data\sweep\real_situations.csv")); B=D.loc[ix[bad],["file","n","port","defender_character","action_state","action_frame","posture","press","height","it_worked"]].copy(); B["j"]=j[bad]; B["typ"]=typ[bad]; print(B.to_string())
json.dump([[r.file,int(r.n),int(r.port)-1] for r in B.itertuples()],open("bad.json","w"))

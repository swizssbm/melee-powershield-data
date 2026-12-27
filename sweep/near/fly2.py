import numpy as np, pandas as pd
from pack import C,PO,SP,ks,W1,D
z=np.load("fly_all.npz"); A=z["A"].astype(float); B=z["B"].astype(float); L=np.load("las_real.npz"); P=L["P"].astype(float); R=L["R"]; F4=("digital","zps","adt49","adt94"); HP=[60,55,50,45,40,35,30,25,20,15,10,5]
KN={49:"pill",95:"homing missile",95.1:"super missile",94:"Charge Shot",99:"turnip",58:"Link bomb",59:"YL bomb",60:"Link boomerang",61:"YL boomerang",106:"ice block",86:"egg",48:"Mario fireball",105:"Luigi fireball",89:"Thunder Jolt"}
top=[[np.flatnonzero(A[k,:,:,g,:,0].sum((0,1))>0).max()/10 for g in (0,1)] for k in range(len(ks))]; print("highest slot used, hit/near",dict(zip([KN[k] for k in ks],top))); f=[(A[:,:,:,g,250:].sum((0,1,2)).sum(0)[0]/A[:,:,:,g].sum((0,1,2)).sum(0)[0]).round(4) for g in (0,1)]; print("share of amount above 25 units",f)
print("thinnest slots: flights-by-stance samples empty below 15 units, any character/stance",[(KN[ks[k]],float((A[k,:,:,:2,3:150,0].sum(2)==0).mean().round(4))) for k in range(len(ks))])
def ratio(q): return q[...,1:].sum(-2)/q[...,:1].sum(-2)
# heights seen in real matches
r=pd.read_csv(D+r"\data\sweep\real_situations.csv",usecols=["kind","ist","height"],low_memory=False); r["k"]=np.where((r.kind==95)&(r.ist==1),95.1,r.kind); print("kind: real heights 1% / 99%, share of the 0-30 range; main number inside it")
M=[]
for k in range(len(ks)):
    h=r.height[r.k==ks[k]]; lo,hi=h.quantile([.01,.99]); a,b=max(0,int(lo*10)),int(hi*10)+1; X=A[k,:,:,:2]; al=np.nanmean(ratio(X.sum(2)),(0,1)); q=X[:,:,:,a:b].sum(2); n=q[...,0].sum(-1)>.5; w=ratio(q); w[~n]=np.nan; w=np.nanmean(w,(0,1)); M.append(w); print(f"  {KN[ks[k]]:15s} n={len(h):4d} {lo:5.1f} to {hi:5.1f} | all heights {al[:2].round(2)} | those heights {w[:2].round(2)} {w[1]/w[0]:.1f}x")
print("all 14, real heights only",np.mean(M,0).round(2))
# by stance, all 14 equal
x=np.nanmean((A[:,:,:,:2].sum((3,4))[...,1:]/A[:,:,:,:2].sum((3,4))[...,:1]),(0,1)); print("by stance",[(SP[j],x[j,:2].round(2).tolist(),round(x[j,1]/x[j,0],1)) for j in range(8)])
# shield health
ix=[[W1.index((t,h)) for h in range(1,61)] for t in F4]; V=R[:,:,:,ix].astype(float)[...,:2].sum(-1) if R.ndim==5 else None; n=P[...,:2].sum(-1); fr=V.sum(2)/n.sum(2)[...,None,None]; fa=np.nanmean(fr,(0,1)); print("Falco by health 60,55,..",{h:fa[:2,h-1].round(2).tolist() for h in HP}); i12=np.stack([np.interp(range(45,61),HP[::-1],fa[t][[h-1 for h in HP[::-1]]]) for t in range(4)]); print("Falco 45-60 exact",fa[:,44:60].mean(1).round(3),"from 12 values",i12.mean(1).round(3)); i12=np.stack([np.interp(range(20,41),HP[::-1],fa[t][[h-1 for h in HP[::-1]]]) for t in range(4)]); print("Falco 20-40 exact",fa[:,19:40].mean(1).round(3),"from 12 values",i12.mean(1).round(3))
fx=A[:,:,:,:2].sum((3,4))[...,0]; q=B[:,:,:,:2].sum((3,4)); g=(q[...,1:]/q[...,:1]).reshape(*q.shape[:3],4,12); g=np.nanmean(g,(1,2)); m=g.mean(0); print("others by health",{h:m[:2,i].round(2).tolist() for i,h in enumerate(HP)}); s=np.stack([np.interp(range(45,61),HP[::-1],m[t][::-1]) for t in range(4)]).mean(1); print("others 45-60",s.round(2))
np.savez("health.npz",falco=fr.astype("f4"))

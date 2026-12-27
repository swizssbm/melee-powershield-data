# the other projectiles: checks, then main numbers
import numpy as np, json
from pack import C,PO,SP,ks,fly,D
A=fly("fine",300,4).astype(float); B=fly("health",60,48).astype(float); print("missing",int(np.isnan(A[0,:,:,0,0,0]).sum()),int(np.isnan(B[0,:,:,0,0,0]).sum()))
np.savez("fly_all.npz",A=A.astype("f4"),B=B.astype("f4"))
KN={49:"Dr. Mario's pill",95:"Samus's homing missile",95.1:"Samus's super missile",94:"Samus's Charge Shot",99:"Peach's turnip",58:"Link's bomb",59:"Young Link's bomb",60:"Link's boomerang",61:"Young Link's boomerang",106:"Ice Climbers' ice block",86:"Yoshi's egg",48:"Mario's fireball",105:"Luigi's fireball",89:"Pikachu's Thunder Jolt"}
# the two passes are separate runs: full shield must agree
a=A.sum(4); b=B.sum(4)[...,[0,1,13,25,37]]; r=lambda x:(x[...,0,1:]+x[...,1,1:])/(x[...,0,:1]+x[...,1,:1]); x=np.nanmean(r(a),(1,2)); y=np.nanmean(r(b),(1,2)); print("two passes, largest difference in a projectile's average",np.nanmax(np.abs(x-y),0).round(3))
def avg(w,X=A): q=X[:,:,:,w].sum((3,4)); return np.divide(q[...,1:],q[...,:1],out=np.full(q[...,1:].shape,np.nan),where=q[...,:1]>.5)
h,n,bo=avg([0]),avg([1]),avg([0,1]); m=lambda v:np.nanmean(v,(1,2))
print("empty character and stance pairs",np.isnan(h).any(-1).sum(),np.isnan(bo).any(-1).sum()); T=A.sum(4)[...,0]; sh=T/T.sum(3,keepdims=True)
H,N,M=m(h),m(n),m(bo)
for k in np.argsort(-(M[:,1]-M[:,0])): print(f"{KN[ks[k]]:26s} both {M[k].round(2)} {M[k,1]/M[k,0]:.1f}x +{M[k,1]-M[k,0]:.2f} | hit {H[k].round(2)} {H[k,1]/H[k,0]:.1f}x +{H[k,1]-H[k,0]:.2f} | near {N[k,:2].round(2)} near share of the two {np.nanmean(T[k,:,:,1]/(T[k,:,:,0]+T[k,:,:,1])).round(2)}")
print("all 14 equal: both",M.mean(0).round(2),"hit",H.mean(0).round(2))
old=np.load(D+r"\data\sweep\projectiles_by_height.npz",allow_pickle=True); O=old["frames"].astype(float); pn=[str(p) for p in old["projectiles"]]; six=[0,2,4,5,6,7]
print("against the old page (six stances, would hit, equal heights):"); 
for k in range(len(ks)):
    if KN[ks[k]] in pn: v=O[pn.index(KN[ks[k]]),:,:,0]; o=np.nanmean(np.nanmean(v,-1),(0,1)); print("  ",KN[ks[k]],"old",o.round(2),"new",np.nanmean(h[k][:,six],(0,1)).round(2))

# which likelihood model describes ranked presses best? Scored on ranked games the model has not seen (four rounds). usage: rktest.py <group: falco|slow|fox>
# now = the model on the page (older replays only), all = older replays + ranked, ranked = ranked games only. Higher log fit = the timings it expected are closer to the real ones
import sys; from likely import *
g=sys.argv[1]; D=pd.read_pickle("rk_scored.pkl"); D=D[[c for c in D if not c.startswith("p_") and c!="_x"]]; X=design(D); X["ranked"]=D.rk.astype(float); ix=np.flatnonzero((D.grp==g).to_numpy()); q=D.iloc[ix].reset_index(drop=True); X=X.iloc[ix].reset_index(drop=True); Xo=X.drop(columns="ranked"); rk=q.rk.to_numpy(); h=pd.util.hash_array(q.f.to_numpy(dtype=object))%4; n=len(q); U={k:np.zeros(n) for k in("now","all","ranked")}; L={k:np.zeros(n) for k in U}
st=pickle_start=None
if g=="fox": import pickle; st=pickle.load(open("rk_fits.pkl","rb"))
for k in (range(4) if len(sys.argv)<3 else [int(sys.argv[2])]):
    te=(h==k)&rk
    for nm,tr,XX in (("now",~rk,Xo),("all",h!=k,X),("ranked",rk&(h!=k),Xo)):
        s=None if g!="fox" else st[nm]["falco"]["A"]; f=fit(q,XX,tr,g,start=s); U[nm][te]=f["u"][te]; L[nm][te]=f["L"][te]
if len(sys.argv)>2: rk=rk&(h==int(sys.argv[2]))
soft=q.soft.to_numpy(bool); z=q.zt.to_numpy(bool); m=rk&~soft&~z
def auc(a,b): r=pd.Series(np.r_[a,b]).rank().to_numpy(); return (r[:len(a)].sum()-len(a)*(len(a)+1)/2)/(len(a)*len(b))
game=pd.Series(q.f[m].to_numpy())
for nm in U: d=np.log(L[nm][m])-np.log(L["now"][m]); e=pd.Series(d).groupby(game.to_numpy()).sum(); print(f"{g} {nm:7s} presses {m.sum()} log fit {np.log(L[nm][m]).mean():.4f} (better than now by {d.mean():+.4f} +- {1.96*np.sqrt((e**2).sum())/m.sum():.4f}) | attempts {U[nm][m].sum():.0f} | known ordinary shields {(rk&soft).sum()} score {U[nm][rk&soft].mean()*100:.0f}% | ZPS tries {(rk&z).sum()} score {U[nm][rk&z].mean()*100 if (rk&z).any() else 0:.0f}%")

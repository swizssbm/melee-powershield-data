# which likelihood model describes ranked presses best? Scored on ranked games the model has not seen (four rounds). usage: rktest.py <group: falco|slow|fox> [<round 0-3>], then rktest.py sum <group>
# now = the model for the older replays, ranked = ranked games only, rank = ranked games only and it knows the defender's rank, own = a model for each rank. Higher log fit = the timings it expected are closer to the real ones
import sys,pickle; from likely import *
NM=("now","ranked","rank","own")
def report(g,q,L,U,m0):
    soft=q.soft.to_numpy(bool); z=q.zt.to_numpy(bool); m=m0&~soft&~z; RK=q.dr.to_numpy()
    for nr,rr in (("every rank",m0),("Master",RK==3),("Diamond",RK==2),("Platinum",RK==1)):
        a=m&rr; game=q.f[a].to_numpy()
        if a.sum()<50: continue
        for nm in NM: d=np.log(L[nm][a])-np.log(L["ranked"][a]); e=pd.Series(d).groupby(game).sum(); b=m0&rr; print(f"{g} {nr:10s} {nm:6s} presses {a.sum()} log fit {np.log(L[nm][a]).mean():.4f} (better than ranked by {d.mean():+.4f} +- {1.96*np.sqrt((e**2).sum())/a.sum():.4f}) | attempts {U[nm][a].sum():.0f} = {100*U[nm][a].mean():.0f}% | known ordinary shields {(b&soft).sum()} score {U[nm][b&soft].mean()*100 if (b&soft).any() else 0:.0f}% | ZPS tries {(b&z).sum()} score {U[nm][b&z].mean()*100 if (b&z).any() else 0:.0f}%")
if sys.argv[1]=="sum":
    g=sys.argv[2]; P=[pickle.load(open(f"rkt_{g}_{k}.pkl","rb")) for k in range(4)]; q=P[0][0]; L={n:sum(p[1][n] for p in P) for n in NM}; U={n:sum(p[2][n] for p in P) for n in NM}; report(g,q,L,U,q.rk.to_numpy()); sys.exit()
g,k=sys.argv[1],int(sys.argv[2]); D=pd.read_pickle("rk_table.pkl"); X=pd.read_pickle("rk_design.pkl"); ix=np.flatnonzero((D.grp==g).to_numpy()); q=D.iloc[ix].reset_index(drop=True); X=X.iloc[ix].reset_index(drop=True).drop(columns="ranked"); Xo=X.drop(columns=["diamond","platinum"]); rk=q.rk.to_numpy(); RK=q.dr.to_numpy(); h=pd.util.hash_array(q.f.to_numpy(dtype=object))%4; n=len(q); U={x:np.zeros(n) for x in NM}; L={x:np.zeros(n) for x in NM}; te=(h==k)&rk
def st(tr,XX): # Fox starts from the timing of Falco's attempts
    if g!="fox": return None
    if not hasattr(st,"F"): i=np.flatnonzero((D.grp=="falco").to_numpy()&D.rk.to_numpy()); X2=pd.read_pickle("rk_design.pkl").iloc[i].reset_index(drop=True).drop(columns="ranked"); st.F=fit(D.iloc[i].reset_index(drop=True),X2,np.ones(len(i),bool),"falco")["A"]
    return st.F
for nm,tr,XX in (("now",~rk,Xo),("ranked",rk&(h!=k),Xo),("rank",rk&(h!=k),X)): f=fit(q,XX,tr,g,start=st(tr,XX)); U[nm][te]=f["u"][te]; L[nm][te]=f["L"][te]
for r in (1,2,3):
    a=te&(RK==r); tr=rk&(h!=k)&(RK==r)
    if a.any(): f=fit(q,Xo,tr,g,start=st(tr,Xo)); U["own"][a]=f["u"][a]; L["own"][a]=f["L"][a]
pickle.dump((q,L,U),open(f"rkt_{g}_{k}.pkl","wb")); print(g,k,"done")

# the likelihood model on replays it has not seen: four rounds, each fitted on three quarters of the replays and scored on the rest.
# In the scoring it is not told which presses are ZPS tries, so tries should score high and known ordinary shields low
from likely import *
d=table(); X=design(d); h=pd.util.hash_array(d.f.to_numpy(dtype=object))%4; XT=X.copy(); XT.loc[d.zt.to_numpy(bool),["press_zps","press_adt","press_late"]]=0.; U=np.zeros(len(d)); L=np.zeros(len(d)); W=np.zeros(len(d))
def score(f,d,X):
    """likelihood of being an attempt, for presses the fit has or hasn't seen"""
    b,t2=d.b.to_numpy(),d.t2.to_numpy(); lo,n,_=AX[d.grp.iloc[0]]; pi=1/(1+np.exp(-X[list(f["raw"])].to_numpy(float)@np.array(list(f["raw"].values())))); a=f["A"][b]
    if d.grp.iloc[0]=="falco": has=np.isfinite(t2); b2=np.where(has&(t2>=lo)&(t2<lo+n),np.floor(np.nan_to_num(t2)-lo),-1).astype(int); a=np.where(has,(1-f["rho"])*a+f["rho"]*np.where(b2>=0,f["A"][np.maximum(b2,0)],0),a)
    return pi*a/(pi*a+(1-pi)*f["B"][b]+1e-12)
for k in range(4):
    A=None
    for g in GROUPS:
        ix=np.flatnonzero((d.grp==g).to_numpy()); q=d.iloc[ix].reset_index(drop=True); tr=h[ix]!=k; f=fit(q,X.iloc[ix].reset_index(drop=True),tr,g,start=A if g=="fox" else None); A=f["A"] if g=="falco" else A; te=~tr; U[ix[te]]=score(f,q,XT.iloc[ix].reset_index(drop=True))[te]; L[ix[te]]=f["L"][te]; W[ix[te]]=f["u"][te]
def apart(a,b): r=pd.Series(np.r_[a,b]).rank().to_numpy(); return (r[:len(a)].sum()-len(a)*(len(a)+1)/2)/(len(a)*len(b))
for g in GROUPS:
    G=(d.grp==g).to_numpy(); z,s=G&d.zt.to_numpy(bool),G&d.soft.to_numpy(bool); n=G&~z&~s; print(f"{g:5s} ZPS tries {z.sum()}: {U[z].mean()*100:.0f}% on average, {100*(U[z]<.5).mean():.0f}% under half | ordinary shields {s.sum()}: {U[s].mean()*100:.0f}% on average, {100*(U[s]>.5).mean():.0f}% over half | told apart {apart(U[z],U[s]):.3f} (1 = always, 0.5 = guessing) | average log fit {np.log(L[n]).mean():.4f}")

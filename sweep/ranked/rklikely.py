# how likely every ranked press was an attempt. Three versions side by side: now = the model as it is (fitted on the older replays), all = fitted again on everything, ranked = fitted on ranked games alone.
# usage: rklikely.py prep, then "fit <falco|slow> <now|all|ranked>" for all six (they can run side by side), then "fit fox <...>" (it starts from Falco's timing), then rklikely.py join -> likely.pkl, rk_scored.pkl, rk_fits.pkl
import pickle,sys,time,pandas as pd,numpy as np; W=sys.argv[1]; A=sys.argv[2:]; sys.argv=["x"]
import tags,likely; from likely import *; from scanio import sides
T0=time.time(); NM=("ranked",) # rktest.py: ranked games alone, with the rank as one of the clues, describe ranked games they have not seen best
def ranks(D):
    """1 = Platinum, 2 = Diamond, 3 = Master, 0 = not a ranked match: the defender's rank"""
    import json,os; H={}; S=os.environ.get("RK_LISTS","../rk"); RK={"Platinum":1,"Diamond":2,"Master":3}
    for g in ("rest","falco","dr","df","pf","pr","xr","xf","yr","yf","zr","zf"):
        if os.path.exists(f"{S}/heads_{g}.json"): H.update({n:{p:RK.get(x,0) for p,x in zip(h["ports"],sides(n,[y.split()[0] if y else "" for y in h["names"] or ["",""]]))} for n,h in json.load(open(f"{S}/heads_{g}.json")).items() if "ports" in h})
    return np.array([H[f].get(i,0) if f in H else 0 for f,i in zip(D.f,D.i)])
if W=="prep":
    d=load(); d=d[d.src=="rk"]; tags.BT=pickle.load(open("btns_9.pkl","rb")); d["t"]=d.tb.where(d.tb.notna(),d.j); d=d[(d.up==1)&(d.t>=LO)&(d.t<HI)&(d.press!="buf")].copy(); x=[tags.tag(r) for r in d.itertuples()]; d["tag"],d["gap"],d["A"]=zip(*x)
    pd.concat([pd.read_pickle("tags_old.pkl"),d],ignore_index=True).to_pickle("tags.pkl"); print("ranked presses near a projectile, close in time",len(d),d.tag.value_counts().to_dict(),"| A held",d[d.A==1].tag.value_counts().to_dict())
    D=table(); rk=(D.src=="rk").to_numpy(); D["rk"]=rk; D.loc[rk,"src"]="zip"; X=design(D); X["ranked"]=rk.astype(float); D["dr"]=ranks(D); assert (D.dr[rk]>0).all(); X["diamond"]=(D.dr==2).to_numpy(float); X["platinum"]=(D.dr==1).to_numpy(float); D.to_pickle("rk_table.pkl"); X.to_pickle("rk_design.pkl"); print("scored",len(D),"ranked",rk.sum(),round(time.time()-T0),"s")
elif W=="fit":
    g,nm=A; D=pd.read_pickle("rk_table.pkl"); X=pd.read_pickle("rk_design.pkl"); ix=np.flatnonzero((D.grp==g).to_numpy()); q=D.iloc[ix].reset_index(drop=True); X=X.iloc[ix].reset_index(drop=True); X=X if nm=="all" else X.drop(columns="ranked"); rk=q.rk.to_numpy()
    f=fit(q,X,{"now":~rk,"all":np.ones(len(q),bool),"ranked":rk}[nm],g,start=pickle.load(open(f"rkf_falco_{nm}.pkl","rb"))["A"] if g=="fox" else None); f["ix"]=ix; pickle.dump(f,open(f"rkf_{g}_{nm}.pkl","wb")); print(g,nm,len(q),round(time.time()-T0),"s")
else:
    D=pd.read_pickle("rk_table.pkl"); rk=D.rk.to_numpy(); n=(~D.soft).to_numpy(); F={nm:{g:pickle.load(open(f"rkf_{g}_{nm}.pkl","rb")) for g in GROUPS} for nm in NM}
    for nm in NM:
        p=np.zeros(len(D))
        for f in F[nm].values(): p[f["ix"]]=f["r"]
        D["p_"+nm]=np.where(D.soft,0.,p)
    for g in GROUPS:
        for nm in NM: f=F[nm][g]; print(g,nm,"attempts",np.round(f["A"],3).tolist(),"\n      ordinary",np.round(f["B"],3).tolist(),"\n     ",{k:round(float(v),2) for k,v in f["w"].items()})
        for s,m in (("ranked",rk),("own",(D.src=="own").to_numpy()),("others",(D.src=="zip").to_numpy()&~rk)):
            q=D[n&m&(D.grp==g).to_numpy()]
            if len(q): r=q.how=="reflected"; print(f"  {g} {s}: presses {len(q)}, attempts",{nm:round(q['p_'+nm].sum()) for nm in NM},"worked %",{nm:round(float(100*np.average(r,weights=q['p_'+nm]+1e-9)),1) for nm in NM})
    q=D[n&rk].copy(); print(q.groupby("kind")[["p_"+x for x in NM]].sum().round().assign(presses=q.groupby("kind").size()).sort_values("p_ranked",ascending=False).to_string()); D.to_pickle("rk_scored.pkl"); pickle.dump(F,open("rk_fits.pkl","wb"))
    # what the ranked moments use: the fit on ranked games alone (rktest.py: it describes ranked games it has not seen better than the model fitted on the older replays)
    q["p"]=q.p_ranked; q.reset_index(drop=True).to_pickle("likely.pkl"); print("likely.pkl",len(q),"presses",round(q.p.sum()),"attempts")

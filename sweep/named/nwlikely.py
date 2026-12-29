# how likely every press in the replays with player names was an attempt (Cody Schwab's folder and the tournament sets). Like ranked/rklikely.py, but learned from these replays alone.
# usage: nwlikely.py prep, then "test <falco|slow|fox>" side by side (which model describes unseen games best), then nwlikely.py fit -> likely.pkl
import pickle,sys,time,json,numpy as np,pandas as pd; W=sys.argv[1]; A=sys.argv[2:]; sys.argv=["x"]
import tags,likely; from likely import *; import impact
T0=time.time()
def answers(): # data/powershield_attempts.csv stays out: it is about other replays, and their names can be the same
    R={}
    for f in glob.glob("zz_zip_*.json"):
        for r in json.load(open(f))[1]: R[(r[0],r[2])]=(r[3],r[5],r[7]=="reflected")
    return R
likely.answers=impact.answers=answers
FEAT={"game":[],"person":[],"clues":["cody","tournament"],"clues2":["cody","cody_fox","tournament","online_ranked"]}
if W=="prep":
    from people import person; pickle.dump({},open("teams.pkl","wb"))
    d=load(); tags.BT=pickle.load(open("btns_9.pkl","rb")); d["t"]=d.tb.where(d.tb.notna(),d.j); d=d[(d.up==1)&(d.t>=LO)&(d.t<HI)&(d.press!="buf")].copy(); x=[tags.tag(r) for r in d.itertuples()]; d["tag"],d["gap"],d["A"]=zip(*x); d.to_pickle("tags.pkl"); print("presses near a projectile, close in time",len(d),d.tag.value_counts().to_dict(),"| A held",d[d.A==1].tag.value_counts().to_dict())
    from sit import SL; D=table(); D["pn"]=[person(f,int(i),SL[int(c)] if c<27 else None,None)[0] for f,i,c in zip(D.f,D.i,D.ch)]
    D["src"]="zip"; X0=design(D); D["src"]="own"; w=D.who.copy(); D["who"]=D.pn; X1=design(D); D["who"]=w; G=json.load(open("games.json"))
    c=(D.pn=="Cody Schwab").to_numpy(); X1["cody"]=c.astype(float); X1["cody_fox"]=(c&(D.ch==1).to_numpy()).astype(float); X1["tournament"]=(~D.f.str.startswith("cs_")).to_numpy(float); X1["online_ranked"]=np.array([(G[f]["mid"] or "").startswith("mode.ranked") for f in D.f],float)
    X1["g_habit"]=X0.habit; X1["g_habit_known"]=X0.habit_known; D["src"]=np.where(D.f.str.startswith("cs_"),"cody","zip"); D.to_pickle("nw_table.pkl"); X1.drop(columns="others").to_pickle("nw_design.pkl"); print("scored",len(D),D[~D.soft].groupby(["grp","src"]).size().to_dict(),"ZPS tries",int(D.zt.sum()),"known ordinary shields",D[D.soft].groupby("grp").size().to_dict(),round(time.time()-T0),"s"); sys.exit()
D=pd.read_pickle("nw_table.pkl"); X=pd.read_pickle("nw_design.pkl"); EX=["cody","cody_fox","tournament","online_ranked","g_habit","g_habit_known"]
def des(X,v):
    Z=X.drop(columns=EX); 
    if v=="game": Z["habit"]=X.g_habit; Z["habit_known"]=X.g_habit_known
    for c in FEAT[v]: Z[c]=X[c]
    return Z
def rankedL(q,X): # the ranked matches' model, for a Master defender, on these presses
    g=q.grp.iloc[0]; f=pickle.load(open(f"../rkw/rkf_{g}_ranked.pkl","rb")); Z=des(X,"game"); Z["diamond"]=Z["platinum"]=0.; pi=1/(1+np.exp(-sum(Z[c].to_numpy(float)*v for c,v in f["raw"].items() if c in Z))); LO_,NB_,_=AX[g]; b=q.b.to_numpy(); a=f["A"][b]
    if g=="falco": t2=q.t2.to_numpy(); has=np.isfinite(t2); b2=np.where(has&(t2>=LO_)&(t2<LO_+NB_),np.floor(np.nan_to_num(t2)-LO_),-1).astype(int); a=np.where(has,(1-f["rho"])*a+f["rho"]*np.where(b2>=0,f["A"][np.maximum(b2,0)],0),a)
    o=(1-pi)*f["B"][b]; return pi*a+o,pi*a/(pi*a+o+1e-12)
if W=="test":
    g=A[0]; ix=np.flatnonzero((D.grp==g).to_numpy()); q=D.iloc[ix].reset_index(drop=True); X=X.iloc[ix].reset_index(drop=True); h=pd.util.hash_array(q.f.to_numpy(dtype=object))%4; L={v:np.zeros(len(q)) for v in FEAT}; U={v:np.zeros(len(q)) for v in FEAT}
    for k in range(4):
        st=None
        if g=="fox": i=np.flatnonzero((D.grp=="falco").to_numpy()); st=fit(D.iloc[i].reset_index(drop=True),des(pd.read_pickle("nw_design.pkl").iloc[i].reset_index(drop=True),"person"),np.ones(len(i),bool),"falco")["A"]
        for v in FEAT: f=fit(q,des(X,v),h!=k,g,start=st); te=h==k; L[v][te]=f["L"][te]; U[v][te]=f["u"][te]
    L["ranked model"],U["ranked model"]=rankedL(q,X); soft=q.soft.to_numpy(bool); z=q.zt.to_numpy(bool)
    for nm,m0 in (("all",np.ones(len(q),bool)),("Cody Schwab",(q.src=="cody").to_numpy()),("tournaments",(q.src=="zip").to_numpy())):
        m=m0&~soft&~z
        for v in L: d=np.log(L[v][m])-np.log(L["game"][m]); e=pd.Series(d).groupby(q.f[m].to_numpy()).sum(); print(f"{g} {nm:14s} {v:13s} presses {m.sum()} log fit {np.log(L[v][m]).mean():.4f} (against game {d.mean():+.4f} +- {1.96*np.sqrt((e**2).sum())/m.sum():.4f}) | attempts {100*U[v][m].mean():.0f}% | ordinary shields {(m0&soft).sum()} score {100*U[v][m0&soft].mean() if (m0&soft).any() else 0:.0f}% | ZPS tries {(m0&z).sum()} score {100*U[v][m0&z].mean() if (m0&z).any() else 0:.0f}%")
else:
    # Falco's lasers: learned from these replays (test: it describes unseen games of this set better than the ranked matches' model, by 0.009 +- 0.003 a press; more clues or one habit per person changed nothing).
    # Everything else: the ranked matches' model for a Master defender. There are only 1,441 and 1,344 such presses here, and a model learned from them gives known ordinary shields nearly the same score as the rest
    # (slower projectiles 29% against 32%, Fox's lasers 37% against 45%). The ranked one gives them 13% against 22% and 4% against 17%, and describes the timings equally well
    p=np.zeros(len(D)); F={}
    for g in ("falco","slow","fox"):
        ix=np.flatnonzero((D.grp==g).to_numpy()); q=D.iloc[ix].reset_index(drop=True); x=X.iloc[ix].reset_index(drop=True)
        if g=="falco": F[g]=fit(q,des(x,"game"),np.ones(len(ix),bool),g); p[ix]=F[g]["r"]; print(g,"attempts",np.round(F[g]["A"],3).tolist(),"\n   ordinary",np.round(F[g]["B"],3).tolist(),"\n  ",{k:float(v) for k,v in F[g]["w"].items()})
        else: p[ix]=np.where(q.zt.to_numpy(bool),1.,rankedL(q,x)[1])
    D["p"]=np.where(D.soft,0.,p); q=D[~D.soft].reset_index(drop=True); q.to_pickle("likely.pkl"); pickle.dump(F,open("nw_fits.pkl","wb")); print("likely.pkl",len(q),"presses",round(q.p.sum()),"attempts",q.groupby(["grp","src"]).p.agg(["size","sum"]).round().to_dict("index"))

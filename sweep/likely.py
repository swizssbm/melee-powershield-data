# How likely is each shield press a powershield attempt? Nobody can label intent, so it is worked out from how presses bunch up.
# A press is either an attempt (its timing is tight around the moment it was aimed at) or an ordinary shield (its timing is spread out).
# Context decides how likely an attempt is before looking at the timing; the timing then moves that up or down. Fitted together with EM.
import sys
from rule import *
from impact import TOUCH,BOOM,GR,answers
LO,HI=-1.5,15.5; NB=17; REACT=16
GROUPS={"falco":[55],"fox":[54],"slow":SLOW}
def table(react=REACT):
    OLD=answers()
    d=prep(); same=(d.up==0)&d.pre.isna()&(d.how=="hit")&(d.j.abs()<=1)&pd.Series([k in OLD for k in zip(d.f,d.n)],index=d.index); d.loc[same,"t"]=d.t[same].clip(-1,1); d=d[((d.up==1)|same)&~((d.up==1)&(d.how=="hit")&(d.j<0))&d.how.isin(TOUCH)&(d.t>=LO)&(d.t<HI)].copy(); d["grp"]=np.select([d.kind==55,d.kind==54,d.kind.isin(SLOW)],["falco","fox","slow"],"none"); d=d[d.grp!="none"].reset_index(drop=True)
    d["b"]=np.clip(np.floor(d.t-LO).astype(int),0,NB-1)
    # the release time this attacker has been using: the middle one of the last (up to) five shots, short hops only
    pv=[[a for a,ago in p if 17<=a<=36 and ago<1800] if isinstance(p,list) else [] for p in d.prev]; d["use"]=[float(np.median(p)) if p else np.nan for p in pv]; d["nprev"]=[len(p) for p in pv]; d["steady"]=[float(np.ptp(p)) if len(p)>1 else np.nan for p in pv]
    # frames early against a shot with the usual timing instead of the real one
    d["t2"]=np.where(d.sh&d.use.notna(),d.use-d.g,np.nan)
    return d
def habit(d,cut=5.5):
    """how tightly this player's other presses sit around contact, without this press itself. Same game counts three times"""
    key=np.where(d.src=="own",d.who.astype(str),d.f+"|"+d.i.astype(str)); key=pd.Series(key,index=d.index); g=d.grp.where(d.grp=="slow","laser"); near=(d.t<cut).astype(float); out=np.zeros(len(d))
    for lv,w in (((key,g),1.),((d.f,d.i,g),2.)):
        k=pd.Series(list(zip(*lv)),index=d.index); a=near.groupby(k).transform("sum")-near; n=near.groupby(k).transform("size")-1; out+=0; d["_a%d"%int(w)]=a*w; d["_n%d"%int(w)]=n*w
    base=near.groupby(d.grp).transform("mean"); a=d._a1+d._a2+4*base; n=d._n1+d._n2+4; p=np.clip(a/n,.02,.98); return np.log(p/(1-p))-np.log(base/(1-base)), np.log1p(np.minimum(d._n1,200))
def design(d,react=REACT):
    X={}; X["one"]=np.ones(len(d)); h,n=habit(d); X["habit"]=h.to_numpy(); X["habit_known"]=(h*(n>2.5)).to_numpy()
    quick=np.where(d.grp=="slow",d.aage,d.jage.fillna(99)); X["too_soon"]=(quick<react).astype(float)
    for t in ("zps","adt","late"): X["press_"+t]=(d.press==t).astype(float)
    s=d.s0; X["dash"]=(s==20).astype(float); X["run"]=(s==21).astype(float); X["crouch"]=s.between(39,41).astype(float); X["land"]=(s.isin([42,43])|s.between(70,74)).astype(float); X["walk"]=s.between(15,17).astype(float); X["other_state"]=(~(s.isin([14,18,20,21,42,43])|s.between(15,17)|s.between(39,41)|s.between(70,74))).astype(float)
    X["close"]=(d.adist<25).astype(float); X["far"]=(d.adist>60).astype(float); X["low_shield"]=(d.hp<30).astype(float)
    for k in (49,95,99,58,59,60,61,106,94,86,48): X[f"k{k}"]=(d.kind==k).astype(float)
    X["nojump"]=((d.kind==55)&~d.sh).astype(float); return pd.DataFrame(X,index=d.index)
smooth=lambda h:np.convolve(np.r_[h[0],h,h[-1]],[.25,.5,.25],"valid")
def ordinary(d,grp):
    """timing of ordinary shields: presses too soon to be a reaction, and the stretch 8 to 15 frames early, carried on in a straight line"""
    s=d[d.grp==grp]; h=np.bincount(s.b,minlength=NB).astype(float); x=np.arange(NB); far=x>=9; c=np.polyfit(x[far],h[far],1,w=1/np.sqrt(np.maximum(h[far],1)));
    if grp!="slow": c=[0,h[far].mean()]
    o=d[(d.grp=="slow")&(d.src=="zip")]; line=np.maximum(np.polyval(c,x),.2*h[far].mean())
    if grp=="slow": h2=np.bincount(o.b,minlength=NB).astype(float); c2=np.polyfit(x[7:],h2[7:],1); line=np.maximum(np.polyval(c2,x),1)
    return line/line.sum()
def fit(d,X,train,grp,iters=60,ridge=2.,context=True):
    m=(d.grp==grp).to_numpy(); tr=m&train; Z=X.loc[:,[c for c in X if X.loc[tr,c].std()>0 or c=="one"]]; Z=Z if context else Z[["one"]]; cols=list(Z); Z=Z.to_numpy(float); b=d.b.to_numpy(); B=ordinary(d[train],grp); A=np.exp(-.5*(np.arange(NB)-1)**2/4); A[10:]=0; A/=A.sum(); w=np.zeros(Z.shape[1]); rho=.1; t2=d.t2.to_numpy(); b2=np.where(np.isfinite(t2)&(t2>=LO)&(t2<LO+NB),np.floor(np.nan_to_num(t2)-LO),-1).astype(int)
    def dens(A,rho):
        a=A[b];
        if grp!="falco": return a
        has=np.isfinite(t2); a2=np.where(b2>=0,A[np.maximum(b2,0)],0); return np.where(has,(1-rho)*a+rho*a2,a)
    for it in range(iters):
        pi=1/(1+np.exp(-Z@w)); a=pi*dens(A,rho); o=(1-pi)*B[b]; r=a/(a+o+1e-12)
        # timing of attempts: no attempt is assumed to be more than 8 frames off what it was aimed at
        h=np.bincount(b[tr],weights=r[tr],minlength=NB);
        if grp=="falco":
            q=np.where(np.isfinite(t2)&(b2>=0),rho*A[np.maximum(b2,0)]/(dens(A,rho)+1e-12),0); h=np.bincount(b[tr],weights=(r*(1-q))[tr],minlength=NB)+np.bincount(np.maximum(b2,0)[tr],weights=(r*q)[tr],minlength=NB); hs=np.isfinite(t2)&tr; rho=float(np.clip((r*q)[hs].sum()/r[hs].sum(),.005,.5))
        A=smooth(h); A[0:1]=h[0]; A[11:]=0; A/=A.sum()
        for _ in range(3): # logistic step
            pi=1/(1+np.exp(-Z[tr]@w)); G=Z[tr].T@(r[tr]-pi)-ridge*np.r_[0,w[1:]]; H=(Z[tr]*(pi*(1-pi))[:,None]).T@Z[tr]+ridge*np.eye(len(w)); w=w+np.linalg.solve(H,G)
    pi=1/(1+np.exp(-Z@w)); L=pi*dens(A,rho)+(1-pi)*B[b]; r=pi*dens(A,rho)/(L+1e-12); return dict(r=r,pi=pi,L=L,A=A,B=B,rho=rho,w=dict(zip(cols,np.round(w,2))),raw=dict(zip(cols,w)),m=m)
def everyone(d,X,train=None,**k):
    train=np.ones(len(d),bool) if train is None else train; p=np.zeros(len(d)); pi=np.zeros(len(d)); L=np.zeros(len(d)); F={}
    for g in GROUPS: f=fit(d,X,train,g,**k); m=f["m"]; p[m]=f["r"][m]; pi[m]=f["pi"][m]; L[m]=f["L"][m]; F[g]=f
    return p,pi,L,F
if __name__=="__main__":
    d=table(); X=design(d); print(len(d),d.grp.value_counts().to_dict(),"shots with a known usual timing",int(d.t2.notna().sum())); p,pi,L,F=everyone(d,X); d["p"]=p; d["pi"]=pi
    for g,f in F.items(): print(g,"timing of attempts",np.round(f["A"],3).tolist()); print("   ordinary",np.round(f["B"],3).tolist(),"aimed at the usual timing instead",round(f["rho"],3)); print("   ",f["w"])
    d.to_pickle("likely.pkl")
    # unseen replays: fit on half the replays, look at the other half
    hsh=pd.util.hash_array(d.f.to_numpy(dtype=object))%2==0
    for g in GROUPS:
        a=fit(d,X,hsh,g); b=fit(d,X,hsh,g,context=False); te=(d.grp==g).to_numpy()&~hsh; print(g,"unseen presses",int(te.sum()),"average log fit with context",round(float(np.log(a["L"][te]).mean()),4),"timing alone",round(float(np.log(b["L"][te]).mean()),4))
        q=pd.qcut(pd.Series(a["pi"][te]).rank(method="first"),4,labels=False).to_numpy(); bt=d.b.to_numpy()[te]
        for k in range(4): h=np.bincount(bt[q==k],minlength=NB); s=a["pi"][te][q==k].mean(); far=h[10:].mean()*NB/len(bt[q==k]); print(f"   context says {s*100:3.0f}% likely:",h.tolist(),"| ordinary share seen",round(min(1,h[11:].sum()/max(1,(q==k).sum())/max(a['B'][11:].sum(),1e-9)),2),"expected",round(1-s,2))

# How likely is each shield press a powershield attempt? Nobody can label intent, so it is worked out from how presses bunch up.
# A press is either an attempt (its timing is tight around the moment it was aimed at) or an ordinary shield (its timing is spread out).
# Context decides how likely an attempt is before looking at the timing; the timing then moves that up or down. Fitted together with EM.
# Two groups of presses are known (Dec 27):
#   light shields with no click and no Z are ordinary shields. They are never counted, and they say how ordinary shields are spread in time
#   every ZPS try, landed or not (A held, Z and a digital shield press up to 6 frames apart, either one first), is an attempt. Its likelihood is 1.
#   The model learns nothing from those: hardly anyone uses ZPS and 94% of the tries in the first set of replays were one player's, so they say how that player times ZPS, not what other attempts look like.
#   They are only used to check it (likelytest.py)
import sys,json,glob
from rule import *
from impact import TOUCH,BOOM,GR,answers
LO,HI=-1.5,15.5; NB=17; REACT=16
# how presses are lined up in time, by group: first bin, number of bins, the last bin an attempt can be in (8 to 9 frames early).
# Lasers: frames until the laser reaches the body. Everything else: frames until it touches the edge of a normal shield, below 0 when it was already inside (press3.py).
# Slow projectiles come from above as often as from the side, and against the known ZPS tries the shield's edge lines them up much better than the body does
AX={"falco":(LO,NB,10),"fox":(LO,NB,10),"slow":(-7.5,23,16)}
GROUPS={"falco":[55],"fox":[54],"slow":SLOW}
TRY=["same frame","digital, then Z","Z, then digital"]
def past():
    """presses against a projectile that flies past the body (over it, mostly) and only the shield touched: frames until it is level with the body (press2.py)"""
    O={}
    for p in sorted(glob.glob("tx_[0-9].json")):
        for f,i,n,tx,k,j,kind in json.load(open(p)): O[(f,i,n)]=-1. if tx==-9 else tx
    return O
def edge():
    return {(f,i,n):x for p in sorted(glob.glob("ts_[0-9].json")) for f,i,n,x,j,k in json.load(open(p))}
def tagged(d):
    """what was pressed around each press (tags.py): tag, how many frames apart, A already held. zt = a ZPS try"""
    G=pd.read_pickle("tags.pkl"); K={(f,i,n):(t,g,a) for f,i,n,t,g,a in zip(G.f,G.i,G.n,G.tag,G.gap,G.A)}; v=[K.get(k,("?",0,0)) for k in zip(d.f,d.i,d.n)]; d["tag"],d["gap"],d["A"]=zip(*v)
    d["zt"]=(d.press=="zps")|(d.tag.isin(TRY[1:])&(d.A==1)); return d
def ordinary_known():
    """light shields without a click or Z within 6 frames, as rows for the table"""
    d=load(); d=d[(d.press=="soft")&(d.up==1)].copy(); return d
def table(react=REACT):
    OLD=answers()
    d=prep(); d=tagged(d); d["soft"]=False; q=ordinary_known(); q["t"]=q.tb.where(q.tb.notna(),q.j); q["g"]=q.jdel-q.t; q["sh"]=q.jage.notna()&(q.jdel>=17)&(q.jdel<=36); q=tagged(q); q=q[q.tag=="light only"]; q["soft"]=True; d=pd.concat([d,q],ignore_index=True)
    # no body in its way: the old table called these 0 frames early whenever the shield came up on the projectile
    tx=past(); v=[tx.get(k) for k in zip(d.f,d.i,d.n)]; no=d.tb.isna()&(d.up==1)&pd.Series([x is not None for x in v],index=d.index); d.loc[no,"t"]=[float(x) for x,m in zip(v,no) if m]; d.loc[no,"g"]=d.jdel[no]-d.t[no]; d["past"]=d.tb.isna()&(d.up==1)
    same=(d.up==0)&d.pre.isna()&(d.how=="hit")&(d.j.abs()<=1)&pd.Series([k in OLD for k in zip(d.f,d.n)],index=d.index); d.loc[same,"t"]=d.t[same].clip(-1,1); d=d[((d.up==1)|same)&~((d.up==1)&(d.how=="hit")&(d.j<0))&d.how.isin(TOUCH)&(d.t>=LO)&(d.t<HI)].copy(); d["grp"]=np.select([d.kind==55,d.kind==54,d.kind.isin(SLOW)],["falco","fox","slow"],"none"); d=d[d.grp!="none"].reset_index(drop=True)
    # singles only: with two opponents a shield may be meant for the other one (doubles.py)
    M=pd.read_pickle("teams.pkl"); d=d[[M.get(f,(0,2))==(0,2) for f in d.f]].reset_index(drop=True)
    e=edge(); u=np.array([e.get(k,np.nan) for k in zip(d.f,d.i,d.n)],float); sl=(d.grp=="slow").to_numpy(); u=np.where(sl,np.where(np.isfinite(u),u,d.t-np.nanmedian((d.t-u)[sl])),d.t); d["u"]=u
    d["b"]=[int(np.clip(np.floor(x-AX[g][0]),0,AX[g][1]-1)) for x,g in zip(u,d.grp)]
    # the release time this attacker has been using: the middle one of the last (up to) five shots, short hops only
    pv=[[a for a,ago in p if 17<=a<=36 and ago<1800] if isinstance(p,list) else [] for p in d.prev]; d["use"]=[float(np.median(p)) if p else np.nan for p in pv]; d["nprev"]=[len(p) for p in pv]; d["steady"]=[float(np.ptp(p)) if len(p)>1 else np.nan for p in pv]
    # frames early against a shot with the usual timing instead of the real one
    d["t2"]=np.where(d.sh&d.use.notna(),d.use-d.g,np.nan)
    return d
close=lambda d:d.u<np.where(d.grp=="slow",4.5,5.5)
def habit(d):
    """how tightly this player's other presses sit around contact, without this press itself or any ZPS try. Same game counts three times"""
    key=np.where(d.src=="own",d.who.astype(str),d.f+"|"+d.i.astype(str)); key=pd.Series(key,index=d.index); g=d.grp.where(d.grp=="slow","laser"); in_=(~d.soft&~d.zt).astype(float); near=close(d).astype(float)*in_; out=np.zeros(len(d))
    for lv,w in (((key,g),1.),((d.f,d.i,g),2.)):
        k=pd.Series(list(zip(*lv)),index=d.index); a=near.groupby(k).transform("sum")-near; n=in_.groupby(k).transform("sum")-in_; d["_a%d"%int(w)]=a*w; d["_n%d"%int(w)]=n*w
    base=near.groupby(d.grp).transform("sum")/in_.groupby(d.grp).transform("sum"); a=d._a1+d._a2+4*base; n=d._n1+d._n2+4; p=np.clip(a/n,.02,.98); return np.log(p/(1-p))-np.log(base/(1-base)), np.log1p(np.minimum(d._n1,200))
def design(d,react=REACT):
    X={}; X["one"]=np.ones(len(d)); h,n=habit(d); X["habit"]=h.to_numpy(); X["habit_known"]=(h*(n>2.5)).to_numpy()
    quick=np.where(d.grp=="slow",d.aage,d.jage.fillna(99)); X["too_soon"]=(quick<react).astype(float)
    for t in ("adt","late"): X["press_"+t]=((d.press==t)&~d.zt).astype(float)
    s=d.s0; X["dash"]=(s==20).astype(float); X["run"]=(s==21).astype(float); X["crouch"]=s.between(39,41).astype(float); X["land"]=(s.isin([42,43])|s.between(70,74)).astype(float); X["walk"]=s.between(15,17).astype(float); X["other_state"]=(~(s.isin([14,18,20,21,42,43])|s.between(15,17)|s.between(39,41)|s.between(70,74))).astype(float)
    X["others"]=(d.src=="zip").astype(float) # replays that did not come from the ZPS player's folder: fewer shields are attempts there
    X["close"]=(d.adist<25).astype(float); X["far"]=(d.adist>60).astype(float); X["low_shield"]=(d.hp<30).astype(float)
    for k in (49,95,99,58,59,60,61,106,94,86,48): X[f"k{k}"]=(d.kind==k).astype(float)
    X["nojump"]=((d.kind==55)&~d.sh).astype(float); return pd.DataFrame(X,index=d.index)
smooth=lambda h:np.convolve(np.r_[h[0],h,h[-1]],[.25,.5,.25],"valid")
def ordinary(d,grp):
    """timing of ordinary shields, straight from the known ones. A flat spread counts as much as 34 of them, so a rare frame never gets 0"""
    q=d[d.soft&(d.grp==grp)&(np.where(d.grp=="slow",d.aage,d.jage.fillna(99))>=REACT)]; h=np.bincount(q.b,minlength=AX[grp][1])+34/AX[grp][1]; h=smooth(h); return h/h.sum()
def fit(d,X,train,grp,iters=60,ridge=2.,context=True,start=None):
    LO,NB,LAST=AX[grp]; m=(d.grp==grp).to_numpy(); KN=d.zt.to_numpy(bool); soft=d.soft.to_numpy(bool); tr=m&train&~soft&~KN; Z=X.loc[:,[c for c in X if X.loc[tr,c].std()>0 or c=="one"]]; Z=Z if context else Z[["one"]]; cols=list(Z); Z=Z.to_numpy(float); b=d.b.to_numpy(); B=ordinary(d[train],grp); A=np.exp(-.5*(np.arange(NB)+LO+.5)**2/4); A[LAST:]=0; A/=A.sum(); w=np.zeros(Z.shape[1]); rho=.1; t2=d.t2.to_numpy(); b2=np.where(np.isfinite(t2)&(t2>=LO)&(t2<LO+NB),np.floor(np.nan_to_num(t2)-LO),-1).astype(int)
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
        if start is not None: h=h+200*start # too few presses to learn the timing from: Falco's attempts count as 200 of them
        A=smooth(h); A[0:1]=h[0]; A[LAST+1:]=0; A/=A.sum()
        for _ in range(3): # logistic step
            pi=1/(1+np.exp(-Z[tr]@w)); G=Z[tr].T@(r[tr]-pi)-ridge*np.r_[0,w[1:]]; H=(Z[tr]*(pi*(1-pi))[:,None]).T@Z[tr]+ridge*np.eye(len(w)); w=w+np.linalg.solve(H,G)
    pi=1/(1+np.exp(-Z@w)); L=pi*dens(A,rho)+(1-pi)*B[b]; u=pi*dens(A,rho)/(L+1e-12); r=np.where(KN,1.,u); return dict(r=r,u=u,pi=pi,L=L,A=A,B=B,rho=rho,w=dict(zip(cols,np.round(w,2))),raw=dict(zip(cols,w)),m=m)
def everyone(d,X,train=None,**k):
    train=np.ones(len(d),bool) if train is None else train; p=np.zeros(len(d)); pi=np.zeros(len(d)); L=np.zeros(len(d)); F={}
    for g in GROUPS:
        ix=np.flatnonzero((d.grp==g).to_numpy()); f=fit(d.iloc[ix].reset_index(drop=True),X.iloc[ix].reset_index(drop=True),train[ix],g,start=F["falco"]["A"] if g=="fox" else None,**k); p[ix]=f["r"]; pi[ix]=f["pi"]; L[ix]=f["L"]; F[g]=f
    return p,pi,L,F
if __name__=="__main__":
    d=table(); X=design(d); p,pi,L,F=everyone(d,X); d["p"]=np.where(d.soft,0.,p); d["pi"]=pi; d["raw"]=p; n=~d.soft; print(int(n.sum()),"presses,",int(d.soft.sum()),"known ordinary shields,",int(d.zt.sum()),"ZPS tries",d[n].groupby("grp").p.agg(["size","sum"]).round().to_dict())
    for g,f in F.items(): print(g,"timing of attempts",np.round(f["A"],3).tolist()); print("   ordinary",np.round(f["B"],3).tolist(),"aimed at the usual timing instead",round(f["rho"],3)); print("   ",{k:float(v) for k,v in f["w"].items()})
    d[n].drop(columns=["soft","raw"]).reset_index(drop=True).to_pickle("likely.pkl"); d.to_pickle("likely_all.pkl")

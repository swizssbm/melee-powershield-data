# From when.py's exact_*.json: which press frames reflect each real moment, when its projectile arrives, who pressed, and how spread out players' presses are (ideas 10 and 13).
# -> timing.npz (rows of all2.pkl) and spread.json. usage: timing.py
import json,os,sys,numpy as np,pandas as pd
from sit import SL
A0,B0=-10,14 # the press frames when.py tried, counted from the real press
MINE=() # player codes: one player with several accounts. "Port 1" offline in their own folder is theirs too
def load():
    R=pd.read_pickle("all2.pkl").reset_index(drop=True)
    if "ex" in R: # named/nwdata.py keeps everything in one table
        d=np.arange(A0,B0+1); R["hit"]=[next((float(d[i]) for i,c in enumerate(x[0]) if c=="h"),np.nan) for x in R.ex]; R["ref"]=R.hit.fillna(R.u.astype(float)+(R.hit-R.u.astype(float)).groupby(R.grp).transform("median")); return R
    R=pd.read_pickle("all2.pkl").reset_index(drop=True); L=pd.read_pickle("likely.pkl"); Z=__import__("zlist").ZL(); nm={os.path.basename(z[0])+"|"+z[1]:f"z{i:05d}.slp" for i,z in enumerate(Z)}
    K={(nm.get(f,f),n):(w,i,u,g,z) for f,n,w,i,u,g,z in zip(L.f,L.n,L.who,L.i,L.u,L.grp,L.zt)}; q=[K.get(k,(None,None,np.nan,None,False)) for k in zip(R.file,R.n)]; R["pl"],R["port"],R["u"],R["grp"],R["zt"]=zip(*q)
    E={(r[0],r[1],SL[r[2]]):r[6:] for p in range(3) for r in json.load(open(f"exact_{p}.json"))}; R["ex"]=[E.get(k) for k in zip(R.file,R.n,R.who)]
    d=np.arange(A0,B0+1); R["hit"]=[next((float(d[i]) for i,c in enumerate(x[0]) if c=="h"),np.nan) if x else np.nan for x in R.ex] # the first press frame that comes too late, because the hit has already come
    # ref = the frame timing is measured from: the frame of the hit, or where it would have been when the shot misses. Predictions from this frame come closest to what really happened
    R["ref"]=R.hit.fillna(R.u.astype(float)+(R.hit-R.u.astype(float)).groupby(R.grp.fillna("?")).transform("median")); return R
def person(R):
    """one name per player: the tag from the set page where there is one, else the player code. A nameless port in someone else's set counts as its own player in that replay"""
    o=[]
    for f,pl,d,src in zip(R.file,R.pl,R.dname,R.src):
        pl=str(pl or ""); d=d if isinstance(d,str) else ""
        o.append("me" if pl in MINE or src=="own" and pl.lower().startswith("port") else d or (pl if pl and not pl.lower().startswith("port") else f+"|"+pl))
    return np.array(o)
from math import erf
ph=np.vectorize(lambda x:.5*(1+erf(x/2**.5))); G=np.linspace(-40,40,8001); PH=ph(G); cdf=lambda x:np.interp(x,G,PH)
def fit(R,m):
    """middle and spread of a player's presses, in frames against the frame of the hit (below 0 = early). Presses after the hit aren't in the list, so a fit to the whole curve can put any number of them there.
    The early half is all there: the middle is where presses are most common, and the spread is how far from it 68% of the earlier ones lie, taking late ones to spread the same way"""
    r=R[m&R.hit.notna().to_numpy()]; w=r.p.to_numpy(); e=-r.hit.to_numpy(); g=np.arange(-8,-.9,.05); den=[(w*np.exp(-.5*((e-x)/.75)**2)).sum() for x in g]; mu=g[int(np.argmax(den))]
    D=np.linspace(0,14,561); part=np.array([(w*np.clip(np.minimum(e+.5,mu)-np.maximum(e-.5,mu-x),0,1)).sum() for x in D]); return float(mu),float(np.interp(.6827*part[-1],part,D)) # the distance that holds 68% of them, as in a bell curve. A few presses very far off don't move it much
def grids(R,m):
    """share of moments that reflect, by technique and by how long before or after the hit the press comes (quarter frames)"""
    r=R[m]; p=r.p.to_numpy(); e=np.arange(A0,B0+1)[None]-r.ref.to_numpy()[:,None]; b=np.clip(np.round(e*4).astype(int)+120,0,199); return np.arange(-120,80)/4,p.sum(),[np.bincount(b.ravel(),(np.array([[c=="P" for c in x[t]] for x in r.ex])*p[:,None]).ravel(),200) for t in range(4)],np.bincount(b.ravel(),(np.array([[c!="h" for c in x[0]] for x in r.ex])*p[:,None]).ravel(),200)
def chance(g,mu,s,only=False):
    """how often each technique works for presses around mu with spread s. only = leave out presses that come after the hit"""
    e,W,H,N=g; k=cdf((e+.5-mu)/s)-cdf((e-.5-mu)/s); return [float((k*h).sum()/((k*N).sum() if only else W)) for h in H]
if __name__=="__main__":
    R=load(); no=[x is None for x in R.ex]; print("moments",len(R),"without an answer",sum(no),"their share of attempts",round(R.p[no].sum()/R.p.sum(),4)); q=np.array([[[c for c in s] for s in (x or ["?"*25]*4)] for x in R.ex]); print("frames that can't be said, share by frame",(100*np.average(q[:,1]=="?",axis=0,weights=R.p+1e-9)).round(1).tolist())
    P=q=="P"; when=(P*(1<<np.arange(25,dtype="u4"))[None,None]).sum(2).astype("u4"); same=P[:,0,-A0]+2*P[:,2,-A0]; u=np.where(np.isfinite(R.ref),R.ref,0); who=person(R); c=pd.Series(who).astype("category").cat.codes.to_numpy(); pl=np.random.default_rng(11).permutation(c.max()+1)[c]
    np.savez_compressed("timing.npz",pl=pl,when=when,same=same,at=np.clip(np.round(u*4)+40,0,255).astype("u1")); w=R.p; print("players",c.max()+1,"share of attempts by the busiest",round(w[who=="me"].sum()/w.sum(),3),"at Falco's lasers",round(w[(who=="me")&(R.kind==55)].sum()/w[R.kind==55].sum(),3))
    O={}; has=~np.array(no)&np.isfinite(R.ref.to_numpy())&(R.p>0).to_numpy(); me=who=="me"
    for g in ("falco","slow"):
        a=has&(R.grp==g).to_numpy(); O[g]={}
        for n,m in (("one player",a&me),("everyone else",a&~me)):
            mu,s=fit(R,m); G_=grids(R,m); O[g][n]=[round(float(mu),2),round(float(s),2)]; w=R.p[m]; T=[np.average(P[m][:,t,-A0],weights=w) for t in range(4)]; print(g,n,round(w.sum()),"middle",round(mu,2),"spread",round(s,2),"| on the real frame, normal/ZPS/ADT49/ADT94",np.round(100*np.array(T),1).tolist(),"| from the curve",np.round(100*np.array(chance(G_,mu,s,True)),1).tolist(),"| with presses after the hit",np.round(100*np.array(chance(G_,mu,s)),1).tolist())
    json.dump(O,open("spread.json","w")); print(O)

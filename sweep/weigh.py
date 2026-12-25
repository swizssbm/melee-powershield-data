# all real situations in one place, with weights so that no single defending character decides the result
import json,numpy as np,pandas as pd
C=sorted(json.load(open("attrs.json"))); ADT=(43,49,55,61,67,73,79,85,91,94,100,107,114,121,128,134,140); T=["digital","zps"]+[f"adt{v}" for v in ADT]
SLUG=['mario','fox','captain_falcon','donkey_kong','kirby','bowser','link','sheik','ness','peach','ice_climbers','nana','pikachu','samus','yoshi','jigglypuff','mewtwo','luigi','marth','zelda','young_link','dr_mario','falco','pichu','mr_game_and_watch','ganondorf','roy']
def cube(folder):
    if folder[:3]=="xm/": return np.stack([np.load(f"{folder}.{c}.npy") for c in C])
    return np.stack([np.load(f"{folder}/{c}.npy") for c in C])
def rows(name):
    R=json.load(open({"falco":"match55.json","other":"arcrows.json","fox":"match54.json"}[name])); return pd.DataFrame([{k:v for k,v in r.items() if k!="f"} for r in R])
def add_adt(R,V):
    """the ADT people really use: average over the real ADT values pressed"""
    return V
def adtmix(R): # share of each real ADT value, read off the nearest simulated one
    q=R[R.press=="adt"]; v=q.v.clip(43,140); a=np.array(ADT); n=np.abs(v.to_numpy()[:,None]-a[None]).argmin(1); s=np.bincount(n,weights=q.p if "p" in q else None,minlength=len(a)); return s/s.sum()
K=100
def weights(R,minimum=30):
    """char x situation. A character's own attempts, plus as much say for the overall mix as 100 attempts"""
    p=R.p.to_numpy(float) if "p" in R else np.ones(len(R)); n=pd.Series(p).groupby(R.who.to_numpy()).sum(); big=[c for c in n.index if n[c]>=minimum]; big=big or list(n.index); pool=p*R.who.map(lambda c:1/n[c] if c in big else 0).to_numpy(dtype=float); pool=pool/pool.sum(); W=np.zeros((len(C),len(R)))
    for i,c in enumerate(C): own=(R.who==c).to_numpy()*p; m=own.sum(); W[i]=(own+K*pool)/(m+K)
    return W,pool
def table(V,W,ix=None):
    """per character mean of each technique"""
    w=W if ix is None else W*ix[None]; s=w.sum(1,keepdims=True); return np.einsum("cs,cst->ct",w/np.where(s>0,s,1),V)
FILE=[("falco","match55.json","match"),("other","arcrows.json","arcm"),("fox","match54.json","match54"),("falco","x55.json","xm/55"),("other","xarc.json","xm/arc"),("fox","x54.json","xm/54")]
def everything():
    """all three sets together: one table of situations with both players' details, and char x situation x technique"""
    from meta import look
    from sit import load
    d,_=load(); port={(a,b):c for a,b,c in zip(d.file,d.n,d.i)}; O=[]; V=[]
    for fi,(nm,f,cu) in enumerate(FILE):
        R=json.load(open(f))
        if not R: continue
        for r in R:
            p=r["port"] if r.get("port") is not None else port.get((r["file"],r["n"])); own="falco" if nm=="falco" else "fox" if nm=="fox" else SLUG[r["own"]] if 0<=r["own"]<27 else None
            m=look(r["src"],r["file"],p,r["who"],own); k=r["kind"] if nm=="other" else 55 if nm=="falco" else 54
            O.append(dict(set_=nm,kind=k,ist=r.get("ist"),src=r["src"],file=r["file"],n=r["n"],who=r["who"],own=own,s=r["s"],fr=r["fr"],face=r["face"],w=r["w"],sx=r["sx"],hp=r["hp"],press=r.get("rpress",r["press"]),v=r["v"],y=r["y"] if nm!="other" else (r["f"][16] or r["f"][17] or r["f"][18])[1],dname=m["dn"],delo=m["de"],aname=m["an"],aelo=m["ae"],stage=m["stage"],set=m["set"],old=fi<3))
        V.append(cube(cu))
    D=pd.DataFrame(O); V=np.concatenate(V,1)
    # the attempt rule (rule.py, impact.py): a press that is more likely than not meant for the projectile
    q=pd.read_pickle("likely.pkl"); Z=__import__("zlist").ZL(); import os; nm={os.path.basename(z[0])+"|"+z[1]:f"z{i:05d}.slp" for i,z in enumerate(Z)}
    K={(nm.get(f,f),n):p for f,n,p in zip(q.f,q.n,q.p)}; key=list(zip(D.file,D.n)); D["p"]=[K.get(k,0.) for k in key]; print("not in the press list",sum(k not in K for k in key)); return D,V

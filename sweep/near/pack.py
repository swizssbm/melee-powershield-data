# raw pieces -> data/sweep/new_simulation.npz, plus the checks against the real game. "any" = work with whatever is finished
import os; HOME=os.environ.get("PS_HOME",".")
import numpy as np, pandas as pd, json, os, sys
D=os.path.join(HOME,r"."); J=json.load(open("las_ways.json")); W1=[tuple(x) for x in J["w1"]]; W2=[tuple(x) for x in J["w2"]]; PO=J["posts"]; C=J["chars"]; F4=("digital","zps","adt49","adt94"); HEAD=20; ks=json.load(open("kinds.json"))
SP=["Standing, facing it","Standing, facing away","Crouching, facing it","Crouching, facing away","Dash toward it","Dash away","Run toward it","Run away"]
def lz(nm,W,H):
    P=np.full((25,8,H,HEAD),np.nan,"f4"); V=np.full((25,8,H,len(W),4),np.nan,"f2")
    for i,c in enumerate(C):
        for j,p in enumerate(PO):
            f=f"las/{c}.{p}.{nm}.npy"
            if os.path.exists(f): a=np.load(f); P[i,j]=a[:,:HEAD]; V[i,j]=a[:,HEAD:].reshape(H,len(W),4)
    return P,V
def fly(mode,S,n):
    A=np.full((len(ks),25,8,3,S,n+1),np.nan,"f4")
    for i,c in enumerate(C):
        for j,p in enumerate(PO):
            f=f"fly/{c}.{p}.{mode}.npy"
            if os.path.exists(f): A[:,i,j]=np.load(f)
    return A
def heights(): m=pd.read_csv(D+r"\data\windows_corrected.csv"); m=m[m.technique=="digital"]; m["c"]=m.character.str.lower().str.replace(".","",regex=False).str.replace("&","and").str.replace(" ","_"); return m
def game(P):
    m=heights(); R=[]
    for q in m.itertuples():
        j=PO.index({"stand":"stand_front","crouch":"crouch_front","dash_forward":"dash_to","dash_back":"dash_away"}[q.posture]); x=P[C.index(q.c),j,q.laser_id-1]
        if np.isfinite(x[0]): R.append((q.c,q.posture,q.laser_id,q.height,q.baseline_no_shield,x[0],x[1],x[2]))
    return pd.DataFrame(R,columns="c post id h game hit near hy".split())
if __name__=="__main__":
    P,V=lz("real",W1,47); print("laser pieces",int(np.isfinite(P[:,:,0,0]).sum()),"of 200"); g=game(P); old=np.load(D+r"\data\sweep\falco_tables.npz"); T=old["frames"][...,:1440][:,[list(old["postures"]).index(p) for p in PO]]; k=np.isfinite(P[:,:,0,0]); d=np.abs(V[...,3].astype(float)-T)[k]; print("totals against the old tables: average difference",d.mean().round(4),"largest",d.max().round(3))
    print("the game says hit:",(g.game=="hit").sum(),"| never hits here:",((g.game=="hit")&(g.hit<.001)).sum(),"\nthe game says it passes:",(g.game=="passed").sum(),"| always hits here:",((g.game=="passed")&(g.hit>.999)).sum(),"\nabsorbed (Link's shield or Nana):",(g.game=="gone").sum(),"| of the Links, stopped by the shield here:",((g.game=="gone")&(g.hy>.001)).sum())
    print(g[((g.game=="hit")&(g.hit<.001))|((g.game=="passed")&(g.hit>.999))].groupby(["c","post"]).agg(n=("h","size"),lo=("h","min"),hi=("h","max"),hit=("hit","mean")).to_string())
    print("share that hit, by stance",dict(zip(PO,np.nanmean(P[...,0],(0,2)).round(3)))); x=P[...,0][k]; print("heights that always / sometimes / never hit:",(x>.995).mean().round(3),((x<=.995)&(x>=.005)).mean().round(3),(x<.005).mean().round(3))

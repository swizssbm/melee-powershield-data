# the page's rows for "each exact situation", "the frame they really pressed" and "the same frame after every jump" worked out again in Python, straight from cov.npz (the rest: moves.py). LAND = how often the ZPS input lands (the page starts at .95)
import os; HOME=os.environ.get("PS_HOME",".")
import os; LAND=float(os.environ.get("LAND",".95"))
import numpy as np,pandas as pd
Z=np.load("cov.npz"); D=pd.read_csv(os.path.join(HOME,r"data\sweep\real_situations.csv"),encoding="utf-8-sig").loc[Z["ix"]]; w0=np.round(200*D.attempt_likelihood.to_numpy())/200; p=Z["p"].astype(int); m=Z["m"].astype(int); X=Z["X"]; who=D.defender_character.to_numpy(); hit=Z["hit"].astype(bool); gap=np.round(Z["gap"]); s=D.action_state.to_numpy(); P0=Z["P0"]
def go(k,way,hitonly=False,chars=True):
    ix=np.flatnonzero(k&(w0>0)); w=w0[ix]; c=pd.Series(w).groupby(who[ix]).sum(); use=c[c>=19.999] if chars else c; ww=np.array([x/(c[h]*len(use)) if h in use.index else 0 for x,h in zip(w,who[ix])]); ok=~np.isnan(X[ix][:,way]); den=(ww[:,None]*ok).sum(0); out=[]; real=[]; best=[]; of=(den>0).sum()
    for t in range(4):
        pp=p[ix][:,way,t]; mm=m[ix][:,way,t]*(pp>0); mm=mm*hit[ix] if hitonly else mm; f=np.arange(96)[None,None]; d=f-pp[:,:,None]; on=((d>=0)&(d<16)&((mm[:,:,None]>>np.clip(d,0,15))&1>0)); num=np.einsum("i,ijk->jk",ww,on.astype(float)); out.append((num/np.where(den>0,den,1)[:,None]).sum(0)); r=on[np.arange(len(ix)),:,P0[ix]]; real.append(((ww[:,None]*r).sum(0)/np.where(den>0,den,1)).sum()); n=ok.sum(1); g=n>9; best.append(of*(ww[g]*on.sum(1).max(1)[g]/n[g]).sum()/ww[g].sum())
    L=lambda a: [a[0],LAND*a[1]+(1-LAND)*(a[0]+a[2])/2,a[2],a[3]]; o=L(out); return round(use.sum()),[f"{x.max():.2f}@{x.argmax()}" for x in o],[f"{x:.2f}" for x in L(real)],[f"{x:.2f}" for x in L(best)]
A=np.ones(len(p),bool); print("all",go(A,3)); print("hit only",go(A,3,True)[1]); print("neutral",go(A,0)[1],"back",go(A,1)[1],"forward",go(A,2)[1]); print("crouch",go(np.isin(s,[39,40,41]),3)[:2]); print("fox",go(who=="fox",3)[:2])

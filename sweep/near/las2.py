import numpy as np, pandas as pd, json
from pack import C,PO,W1,game,D
z=np.load("las_real.npz"); P=z["P"].astype(float); R=z["R"]; F4=("digital","zps","adt49","adt94"); full=[W1.index((t,60)) for t in F4]; V=R[:,:,:,full].astype(float)
g=game(P); a=(g.game=="hit")&(g.hit<.001); b=(g.game=="passed")&(g.hit>.999); print("game hit",(g.game=="hit").sum(),"never here",a.sum(),"| game passes",(g.game=="passed").sum(),"always here",b.sum(),"| Links' shield",((g.game=="gone")&g.c.str.contains("link")).sum(),"stopped by it here",((g.game=="gone")&(g.hy>.001)).sum()); print(g[a|b].groupby("post").size().to_dict()); q=g[(a|b)]; run=[P[C.index(x.c),PO.index("run_to" if x.post=="dash_forward" else "run_away"),x.id-1,0] if x.post.startswith("dash") else np.nan for x in q.itertuples()]; ok=[(r>.001) if x.game=="hit" else (r<.999) for x,r in zip(q.itertuples(),run)]; print("explained by the run that follows",sum(ok),"of",len(ok)); print(q[~np.array(ok)][["c","post","h","game","hit"]].to_string())
old=np.load(D+r"\data\sweep\falco_tables.npz"); T=old["frames"][...,full][:,[list(old["postures"]).index(p) for p in PO]].astype(float); print("totals vs old, 4 techniques: average diff",np.abs(V[...,3]-T).mean().round(5),"means",V[...,3].mean((0,1,2)).round(3),T.mean((0,1,2)).round(3))
S={"8 stances":range(8),"old six":[0,2,4,5,6,7],"Dolphin four":[0,2,4,5]}
def avg(ps,w): # w: which groups
    n=P[:,ps][...,w].sum((2,3)); f=V[:,ps][:,:,:,:,w].sum((2,4)); return np.divide(f,n[...,None],out=np.full(f.shape,np.nan),where=n[...,None]>.02)
for nm,ps in S.items():
    ps=list(ps); print(nm,"shares hit/near/hy/out",(P[:,ps][...,:3].mean((0,1,2))).round(3),round(1-P[:,ps][...,:3].sum(-1).mean(),3))
    for k,w in (("would hit",[0]),("near",[1]),("both",[0,1])): x=np.nanmean(avg(ps,w),(0,1)); n=P[:,ps][...,w].sum(); y=V[:,ps][:,:,:,:,w].sum((0,1,2,4))/n; print("  ",k,"each character and stance equal",x.round(2),"ratio",(x[1]/x[0]).round(2),"+",(x[1]-x[0]).round(2)," | pooled",y.round(2),(y[1]/y[0]).round(2))
b=avg(list(range(8)),[0,1]); h=avg(list(range(8)),[0]); print("by stance, both"); 
for j,p in enumerate(PO): print("  ",p,np.nanmean(b[:,j],0).round(2),"hit only",np.nanmean(h[:,j],0).round(2),"shares",P[:,j,:,:3].mean((0,1)).round(2))
print("by character, both"); x=np.nanmean(b,1); y=np.nanmean(h,1)
for i in np.argsort(-(x[:,1]-x[:,0])): print("  ",C[i],x[i].round(2),"+",(x[i,1]-x[i,0]).round(2),"| hit only",y[i].round(2),"+",(y[i,1]-y[i,0]).round(2))

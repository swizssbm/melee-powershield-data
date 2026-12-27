# the likelihoods against what the known timings alone say, and how well the known ordinary shields predict each other. Needs likely_all.pkl from likely.py
from likely import *
d=pd.read_pickle("likely_all.pkl"); rng=np.random.default_rng(1)
for g in("falco","slow","fox"):
    q=d[(d.grp==g)&d.soft]; q=q[np.where(q.grp=="slow",q.aage,q.jage.fillna(99))>=REACT]; b=q.b.to_numpy(); n=AX[g][1]; o=[]
    for FL in(5,17,34,68,136,272,1000): # leave one tenth out
        s=0; k=rng.integers(0,10,len(b)); 
        for t in range(10): h=smooth(np.bincount(b[k!=t],minlength=n)+FL/n); s+=np.log(h/h.sum())[b[k==t]].sum()
        o.append((FL,round(s/len(b),4)))
    print(g,"ordinary shields left out, how well the rest predict them",o)
def mix(h,A,B): 
    a=.5
    for _ in range(400): r=a*A/(a*A+(1-a)*B+1e-12); a=(h*r).sum()/h.sum()
    return a
ti=d[["grp","src"]].copy()
for g in("falco","slow","fox"):
    n=AX[g][1]; tr=d[(d.grp==("falco" if g=="fox" else g))&d.zt]; so=d[(d.grp==g)&d.soft]; hh=lambda x:smooth(np.bincount(x,minlength=n)+.5)
    for sc in("own","zip"):
        u=d[(d.grp==g)&(d.src==sc)&~d.zt&~d.soft]; H=np.bincount(u.b,minlength=n); e=lambda i,j:mix(H,hh(i)/hh(i).sum(),hh(j)/hh(j).sum()); bs=[e(rng.choice(tr.b,len(tr)),rng.choice(so.b,len(so))) for _ in range(60)]; print(g,sc,len(u),"attempt share: model",round(u.p.mean(),3),"known timings alone",round(e(tr.b,so.b),3),np.percentile(bs,[5,95]).round(2).tolist())

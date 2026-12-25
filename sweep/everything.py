import sys; sys.argv=["x","11599"]
from weigh import *
R,V=everything(); R.to_pickle("all.pkl"); np.save("all.npy",V); print(len(R),V.shape,"likely attempts",round(R.p.sum())); print(R.groupby("set_").p.agg(["size","sum"]).round(0).to_dict())
i4=[0,1,T.index("adt49"),T.index("adt94")]
def m(ix,old=False):
    q=R[ix].reset_index(drop=True); q=q.assign(p=1.) if old else q; n=q.groupby("who").p.sum(); W,_=weights(q,30 if (n>=30).any() else 10); return round(q.p.sum()),[round(float(x),2) for x in np.einsum("cs,cst->ct",W,V[:,ix.to_numpy()][:,:,i4]).mean(0)]
for n,k in (("Falco",R.kind==55),("Fox",R.kind==54),("others",R.set_=="other"),("pill",R.kind==49),("missile",R.kind==95),("turnip",R.kind==99),("Link bomb",R.kind==58),("YL bomb",R.kind==59),("ice",R.kind==106),("boomerang",R.kind==60),("egg",R.kind==86)):
    a,b=m(k&R.old,True),m(k); print(f"{n:10s} old {a[0]:5d} {a[1]} {a[1][1]/a[1][0]:.2f}x | weighted {b[0]:5d} {b[1]} {b[1][1]/b[1][0]:.2f}x")

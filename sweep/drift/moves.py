# the page's numbers worked out again in Python, straight from cov.npz: what somebody catches who goes by the spacing from where Falco jumps and by whether he is moving away, in place or toward them.
# Once for every choice of lasers on the page (WT in timings.js): all 49 the same, as often as Falcos use them, the three most common, the 12 with B on frame 4 to 6. all = how often one press catches every one of the three, or of the 12.
# AT = the best ZPS frame at 45 units per choice of lasers, drift and movement, as written in coverview.js. LAND = how often the ZPS input lands (the page starts at .95). usage: moves.py <melee-ps folder>, next to cov.npz
import os,sys,re,json,numpy as np,pandas as pd
LAND=float(os.environ.get("LAND",".95")); M=sys.argv[1]; Z=np.load("cov.npz"); D=pd.read_csv(M+"/data/sweep/real_situations.csv",usecols=["attempt_likelihood"],encoding="utf-8-sig"); w=np.round(200*D.attempt_likelihood.to_numpy()[Z["ix"]])/200; who=Z["who"]; c=pd.Series(w).groupby(who).sum(); use=c[c>=19.999]; w=np.array([x/(c[h]*len(use)) if h in use.index else 0 for x,h in zip(w,who)])
m=Z["m"].astype(int); p=Z["p"].astype(int); ok=~np.isnan(Z["X"]); g=np.round(Z["gap"]); mv=np.where(Z["gv"]>.5,2,np.where(Z["gv"]<-.5,0,1)); s5=np.floor((45-g)/5+.5).astype(int); one=np.ones(len(w),bool); print("away, in place, toward:",[f"{100*w[mv==i].sum():.0f}%" for i in range(3)])
J=open(M+"/simulator/js/timings.js",encoding="utf-8").read(); USED=np.array(json.loads(re.search(r"USED=(\[.*?\])",J).group(1))); TIM=json.loads(re.search(r"TIM=(\[\[.*?\]\])",J).group(1)); THREE=[4,7,11]; TWELVE=[i for i,t in enumerate(TIM) if 4<=t[0]<=6]
WT=[np.ones(49),USED,np.isin(range(49),THREE)*1.,np.isin(range(49),TWELVE)*1.]
def curve(a,k,sh,land,g=0,every=False):
    G=np.zeros((4,49,140)); W=np.where(k,w,0); den=(W[:,None]*ok[:,a]).sum(0); K=np.zeros((4,len(w),140),"u1") if every else None
    for f in range(16):
        r,t,y=np.nonzero(m[:,a]>>f&1); z=p[r,a,t,y]+f+sh[r]+20; np.add.at(G,(t,y,z),W[r])
        if every: q=WT[g][y]>0; np.add.at(K,(t[q],r[q],z[q]),1)
    L=lambda C: np.stack([C[0],land*C[1]+(1-land)*(C[0]+C[2])/2,C[2],C[3]])
    if every: n=WT[g]>0; full=ok[:,a][:,n].all(1)*W; return L(np.einsum("r,trf->tf",full,(K==n.sum()).astype(float))/full.sum())
    U=WT[g]*(den>0); return L((G*U[None,:,None]/np.where(den>0,den,1)[None,:,None]).sum(1)*(100/U.sum() if g==1 else 1))
S=lambda C: [f"{x.max():.2f}@{x.argmax()-20}" for x in C]; page=json.loads(re.search(r"AT=(\[\[\[.*?\]\]\]);",open(M+"/simulator/js/coverview.js",encoding="utf-8").read()).group(1)); new=[]
for g in range(4):
    print("==",("all 49 the same","as often as used","the three","B on 4 to 6")[g]); new.append([])
    for a,n in enumerate(("neutral","back","forward","real")):
        AT=[int(curve(a,mv==i,s5,1,g)[1].argmax())-20 for i in range(3)]; new[g].append(AT); q=page[g][a]; al=s5+np.array([q[1]-x for x in q])[mv]; C=curve(a,one,al,LAND,g)
        print(n.ljust(8),"AT",AT,"as in the page" if AT==q else f"PAGE HAS {q}","| same frame",S(curve(a,one,s5*0,LAND,g)),"| spacing and movement",S(C),"| all "+str([f"{x[c.argmax()]:.1%}" for x,c in zip(curve(a,one,al,LAND,g,True),C)]) if g>1 else "")
        if a==3: [print("   ",t,S(curve(a,mv==i,s5,LAND,g))) for i,t in enumerate(("away","in place","toward"))]
print("AT="+json.dumps(new,separators=(",",":")))

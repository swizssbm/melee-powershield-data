# the page's numbers worked out again in Python, straight from cov.npz: what somebody catches who goes by the spacing from where Falco jumps and by whether he is moving away, in place or toward them.
# AT = the best ZPS frame at 45 units per drift and movement, as written in coverview.js. LAND = how often the ZPS input lands (the page starts at .95). usage: moves.py <melee-ps folder>, next to cov.npz
import os,sys,re,numpy as np,pandas as pd
LAND=float(os.environ.get("LAND",".95")); M=sys.argv[1]; Z=np.load("cov.npz"); D=pd.read_csv(M+"/data/sweep/real_situations.csv",usecols=["attempt_likelihood"],encoding="utf-8-sig"); w=np.round(200*D.attempt_likelihood.to_numpy()[Z["ix"]])/200; who=Z["who"]; c=pd.Series(w).groupby(who).sum(); use=c[c>=19.999]; w=np.array([x/(c[h]*len(use)) if h in use.index else 0 for x,h in zip(w,who)])
m=Z["m"].astype(int); p=Z["p"].astype(int); ok=~np.isnan(Z["X"]); g=np.round(Z["gap"]); mv=np.where(Z["gv"]>.5,2,np.where(Z["gv"]<-.5,0,1)); s5=np.floor((45-g)/5+.5).astype(int); one=np.ones(len(w),bool); print("away, in place, toward:",[f"{100*w[mv==i].sum():.0f}%" for i in range(3)])
def curve(a,k,sh,land):
    G=np.zeros((4,49,140)); W=np.where(k,w,0); den=(W[:,None]*ok[:,a]).sum(0)
    for f in range(16): r,t,y=np.nonzero(m[:,a]>>f&1); np.add.at(G,(t,y,p[r,a,t,y]+f+sh[r]+20),W[r])
    C=(G/np.where(den>0,den,1)[None,:,None]).sum(1); C[1]=land*C[1]+(1-land)*(C[0]+C[2])/2; return C
S=lambda C: [f"{x.max():.2f}@{x.argmax()-20}" for x in C]; page=eval(re.search(r"AT=(\[\[.*?\]\]);",open(M+"/simulator/js/coverview.js",encoding="utf-8").read()).group(1))
for a,n in enumerate(("neutral","back","forward","real")):
    AT=[int(curve(a,mv==i,s5,1)[1].argmax())-20 for i in range(3)]; q=page[a]; al=s5+np.array([q[1]-x for x in q])[mv]
    print(n.ljust(8),"AT",AT,"as in the page" if AT==q else f"PAGE HAS {q}","| same frame",S(curve(a,one,s5*0,LAND)),"| spacing only",S(curve(a,one,s5,LAND)),"| spacing and movement",S(curve(a,one,al,LAND)))
    if a==3: [print("   ",t,S(curve(a,mv==i,s5,LAND))) for i,t in enumerate(("away","in place","toward"))]

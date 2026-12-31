# the replay page's answers for shielded lasers against cov.npz, box by box. Put a few of the replays in sample/ first
# the replay page's answers for shielded lasers against the full run's, by frame, port and character. same.py <port> low
import sys,glob; import cdplib; from cdplib import *; import numpy as np,pandas as pd
F=[os.path.abspath(f) for f in sorted(glob.glob("sample/*.slp"))]; N={os.path.basename(f) for f in F}
D=pd.read_csv(os.path.join(HOME,r"data\sweep\real_situations.csv"),encoding="utf-8-sig"); Z=np.load("cov.npz")
try:
    w=start(); w.s.settimeout(100); w.js("window.IDS=new WeakMap();{ const o=PSCOVER.situation; PSCOVER.situation=(g,s,n,...r)=>{ const q=o(g,s,n,...r); if(q.m) IDS.set(q.m,[n,s.d,s.c]); return q } } 1"); files(w,F)
    R=json.loads(w.js("""(async()=>{ const nap=t=>new Promise(r=>setTimeout(r,t)); for(let i=0;i<300;i++){ await nap(250); if(/done/.test(document.getElementById('ptext').textContent)) break } const id=PSCATCH.pool.map(q=>IDS.get(q.m)); document.getElementById('catch').scrollIntoView(); await nap(500); for(let i=0;i<300&&(PSCATCH.working||PSCATCH.pool.some(q=>!q.done));i++) await nap(250); const A=PSCATCH.A,o=[]; id.forEach((d,i)=>{ if(A.R[i]) o.push([...d,A.R[i],[...A.P.subarray(i*784,i*784+784)],[...A.M.subarray(i*784,i*784+784)],[...A.V.subarray(i*196,i*196+196)],[...A.H.subarray(i*49,i*49+49)]]) }); return JSON.stringify(o) })()"""))
finally: end()
K={}
for r,ix in enumerate(Z["ix"]):
    d=D.loc[ix]
    if d.file in N: K[(int(d.n),int(d.port)-1,d.defender_character)]=r
hit=0; miss=0; eq=0; box=0; bad=0
for n,q,c,R0,p,m,v,h in R:
    r=K.get((n,q,c))
    if r is None: miss+=1; continue
    hit+=1; a=Z["p"][r].reshape(-1).astype(int); b=Z["m"][r].reshape(-1).astype(int); a=np.where(b>0,a,0); p=np.where(np.array(m)>0,p,0); d=(a!=p)|(b!=np.array(m)); box+=784; bad+=d.sum(); eq+=not d.any() and (np.array(h)==Z["hit"][r]).all() and (np.array(v).reshape(4,49).astype(bool)==~np.isnan(Z["X"][r])).all() and R0==Z["P0"][r]
print(len(R),"shielded lasers on the page,",hit,"also in the full run,",eq,"identical;",bad,"of",box,"windows differ;",miss,"not in the full run;",len(K)-hit,"only in the full run")

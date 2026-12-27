# the recorded moments (hist.py) played out by all 25 characters with every technique. usage: realrun.py <port> <part> <parts> low  -> real/<character>.npy, rows in the order of all2.pkl
import sys; part,parts=int(sys.argv[2]),int(sys.argv[3]); ONLY="special" in sys.argv # special = redo only the moments with a special move or an item idle in them
import cdplib; from cdplib import *; import numpy as np,pandas as pd; from sit import SL
cdplib.PAGE="file:///"+os.getcwd().replace("\\","/")+"/page.html"; A=sorted(json.load(open("attrs.json"))); os.makedirs("real",exist_ok=True); T=time.time()
H={(r["f"],r["n"],SL[r["ch"]]):r for p in range(4) for r in json.load(open(f"hist_{p}.json"))}; S={}
for nm,f in (("falco","match55.json"),("falco","x55.json"),("fox","match54.json"),("fox","x54.json"),("other","arcrows.json"),("other","xarc.json")):
    for r in json.load(open(f)): S[(nm,r["file"],r["n"],r["who"])]=r
a=pd.read_pickle("all2.pkl"); Q=[]; ix=[]
for i,(s,f,n,w) in enumerate(zip(a.set_,a.file,a.n,a.who)):
    h,r=H.get((f,n,w)),S[(s,f,n,w)]
    if not h: continue
    q=dict(rows=[x and x[:13] for x in h["rows"]],stop=h["j"],D=int(r["face"]*h["rows"][69][6]),hp=round(h["hp"][0],2),who=w)
    q.update(dict(f=r["f"],dmg=r["dmg"]) if s=="other" else dict(y=r["y"],fox=s=="fox",**{"from":r["from"]})); Q.append(q); ix.append(i)
P=[k for k,q in enumerate(Q) if any(x and (x[0]>=341 or x[1]==6) for x in q["rows"][:70])] if ONLY else None
if ONLY: Q=[Q[k] for k in P]
if part==0: print("moments",len(Q),"of",len(a)); ONLY or np.save("real/rows.npy",np.array(ix))
try:
    w=start(); w.s.settimeout(280)
    w.js("window.KIN="+open("kin.json").read()+";window.ROWS=[];1")
    for k in range(0,len(Q),1500): w.js("ROWS.push(..."+json.dumps(Q[k:k+1500])+");ROWS.length")
    for c in A[part::parts]:
        if os.path.exists(f"real/{c}.npy") and not ONLY: continue
        o=np.concatenate([np.frombuffer(base64.b64decode(w.js(f"(async()=>GRID.b64(await REAL.run('{c}',ROWS.slice({k},{k+3000}),KIN)))()")),dtype="<f4").reshape(-1,19) for k in range(0,len(Q),3000)]); w.js(f"SS['{c}']=null;delete SS['{c}'];1")
        print(part,c,len(o),"no answer",int(np.isnan(o[:,0]).sum()),np.round(np.nanmean(o,0)[[0,1,3,11]],3),round(time.time()-T),flush=True)
        if ONLY: old=np.load(f"real/{c}.npy").copy(); old[P]=o; o=old
        np.save(f"real/{c}.npy",o)
finally: end()

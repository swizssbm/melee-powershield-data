# every real moment played out by all 25 characters at 12 shield healths (idea 19).
# usage: healthrun.py <port> <part> <parts> low -> health/<character>.npy (moments x 12 x 19, in the order of rows.npy). Needs the files realrun.py needs
import sys; part,parts=int(sys.argv[2]),int(sys.argv[3]); TRY=next((int(a[4:]) for a in sys.argv if a.startswith("try=")),0)
import cdplib; from cdplib import *; import numpy as np,pandas as pd; from sit import SL
cdplib.PAGE="file:///"+os.getcwd().replace("\\","/")+"/page.html"; A=sorted(json.load(open("attrs.json"))); os.makedirs("health",exist_ok=True); T0=time.time(); HP=list(range(60,0,-5))
H={(r["f"],r["n"],SL[r["ch"]]):r for p in range(4) for r in json.load(open(f"hist_{p}.json"))}; S={}
for nm,f in (("falco","match55.json"),("falco","x55.json"),("fox","match54.json"),("fox","x54.json"),("other","arcrows.json"),("other","xarc.json")):
    for r in json.load(open(f)): S[(nm,r["file"],r["n"],r["who"])]=r
a=pd.read_pickle("all2.pkl"); Q=[]; ix=[]
for i,(s,f,n,w) in enumerate(zip(a.set_,a.file,a.n,a.who)):
    h,r=H.get((f,n,w)),S[(s,f,n,w)]
    if not h: continue
    q=dict(rows=[x and x[:13] for x in h["rows"]],stop=h["j"],D=int(r["face"]*h["rows"][69][6]),hp=round(h["hp"][0],2),who=w)
    q.update(dict(f=r["f"],dmg=r["dmg"]) if s=="other" else dict(y=r["y"],fox=s=="fox",**{"from":r["from"]})); Q.append(q); ix.append(i)
if part==0: print("moments",len(Q),"of",len(a)); np.save("rows.npy",np.array(ix))
try:
    w=start(); w.s.settimeout(280); w.js("window.KIN="+open("kin.json").read()+";window.ROWS=[];1")
    if TRY: Q=Q[::len(Q)//TRY]
    for k in range(0,len(Q),1500): w.js("ROWS.push(..."+json.dumps(Q[k:k+1500])+");ROWS.length")
    for c in A[part::parts]:
        if os.path.exists(f"health/{c}.npy") and not TRY: continue
        t=time.time(); o=np.concatenate([np.frombuffer(base64.b64decode(w.js(f"(async()=>GRID.b64(await REAL.healths('{c}',ROWS.slice({k},{k+1000}),KIN,{HP},ARCS.TT)))()")),dtype="<f4").reshape(-1,12,19) for k in range(0,len(Q),1000)]); w.js(f"SS['{c}']=null;delete SS['{c}'];1")
        print(part,c,o.shape,"no answer",int(np.isnan(o[:,0,0]).sum()),"ZPS",np.round(np.nanmean(o[:,:,1],0),2).tolist(),round(time.time()-t,1),round(time.time()-T0),flush=True)
        if TRY: break
        np.save(f"health/{c}.npy",o.astype("f2"))
finally: end()

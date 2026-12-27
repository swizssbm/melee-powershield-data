# level lasers: 47 real heights with every technique, and 0.1-unit heights (Falco and Fox) with four techniques at every shield health. Saves as it goes
import cdplib; from cdplib import *; import numpy as np
cdplib.PAGE="file:///"+SP.replace("\\","/")+"/near/page.html"
part,parts=int(sys.argv[2]),int(sys.argv[3]); A=sorted(json.load(open("attrs.json"))); os.makedirs("las",exist_ok=True); T=time.time()
PO="stand_front stand_back crouch_front crouch_back dash_to dash_away run_to run_away".split(); F4=("digital","zps","adt49","adt94")
W1=[[t,h] for t in ["digital","zps"]+[f"adt{43+i}" for i in range(98)] for h in range(5,61,5)]+[[t,h] for t in F4 for h in range(1,61)]; W2=[[t,h] for t in F4 for h in range(1,61)]
if part==0: json.dump(dict(w1=W1,w2=W2,posts=PO,chars=A),open("las_ways.json","w"))
try:
    w=start(); w.s.settimeout(600); w.js(f"window.W1={json.dumps(W1)};window.W2={json.dumps(W2)};window.HR=GRID.LAS.map(l=>l.y);window.HF=Array.from({{length:300}},(_,i)=>Math.round((.05+i*.1)*1e4)/1e4);1")
    for c in A[part::parts]:
        for p in PO:
            for nm,hs,ws,fox in (("real","HR","W1",0),("falco","HF","W2",0),("fox","HF","W2",1)):
                f=f"las/{c}.{p}.{nm}.npy"
                if os.path.exists(f): continue
                W=W1 if ws=="W1" else W2; full=[W.index([t,60]) for t in F4]
                a=np.frombuffer(base64.b64decode(w.js(f"(async()=>GRID.b64(await COVER.lasers('{c}','{p}',{hs},{ws},{full},{fox})))()")),dtype="<f4").reshape(47 if hs=="HR" else 300,-1); np.save(f,a.astype("f4" if a.shape[1]<100 else "f2") if 0 else a.astype("f2"))
        w.js(f"self.SS&&delete SS['{c}'];1"); print(part,c,round(time.time()-T),flush=True)
finally: end()

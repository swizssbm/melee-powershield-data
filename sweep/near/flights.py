# everything that isn't a level laser. Any number of workers can share the list: each piece is claimed with a lock file, and finished pieces are skipped
# "fine" = 0.1-unit heights at full shield, "health" = 0.5-unit heights at 12 shield health values
import cdplib; from cdplib import *; import numpy as np
cdplib.PAGE="file:///"+SP.replace("\\","/")+"/near/page.html"
A=sorted(json.load(open("attrs.json"))); os.makedirs("fly",exist_ok=True); K=json.load(open("rows.json")); ks=json.load(open("kinds.json")); T=time.time()
PO="stand_front stand_back crouch_front crouch_back dash_to dash_away run_to run_away".split(); F4=("digital","zps","adt49","adt94"); HP=[60,55,50,45,40,35,30,25,20,15,10,5]
M=dict(fine=([[t,60] for t in F4],1,.1,.4),health=([[t,h] for t in F4 for h in HP],12,.5,1.0)); n=0
try:
    w=start(); w.s.settimeout(900); w.js("window.ROWS="+json.dumps(K)+";1")
    for mode in ("fine","health"):
        ways,zi,step,ds=M[mode]
        for c in A:
            for p in PO:
                f=f"fly/{c}.{p}.{mode}.npy"
                if os.path.exists(f): continue
                try: os.close(os.open(f+".lock",os.O_CREAT|os.O_EXCL))
                except FileExistsError: continue
                try:
                    a=np.frombuffer(base64.b64decode(w.js(f"(async()=>GRID.b64(await COVER.flights('{c}','{p}',ROWS,{json.dumps(ways)},{zi},{len(ks)},{step},30,{ds})))()")),dtype="<f4").reshape(len(ks),3,round(30/step),len(ways)+1); np.save(f,a); n+=1; print(mode,c,p,"done",n,"after",round((time.time()-T)/60,1),"min",flush=True)
                finally: os.remove(f+".lock")
            w.js(f"self.SS&&delete SS['{c}'];1")
finally: end()

# Falco's 47 lasers against the 30 finer stances: walking, turning, landing, teetering, in and out of a crouch, and dashes and runs with the stick not pushed all the way
import cdplib; from cdplib import *; import numpy as np
cdplib.PAGE="file:///"+SP.replace("\\","/")+"/near/page.html"
A=sorted(json.load(open("attrs.json"))); os.makedirs("more",exist_ok=True); T=time.time(); F4=("digital","zps","adt49","adt94"); W=[[t,h] for t in F4 for h in range(60,0,-5)]
PO="crouch_down stand_up walk_slow_to walk_mid_to walk_fast_to walk_slow_away walk_mid_away walk_fast_away turn_to_face turn_away landing_front landing_back teeter_front teeter_back".split()+[a+'_'+str(v) for a in ('dash_to','dash_away') for v in (80,85,90,95)]+[a+'_'+str(v) for a in ('run_to','run_away') for v in (65,75,85,95)]
if __name__=="__main__":
    part,parts=int(sys.argv[2]),int(sys.argv[3])
    try:
        w=start(); w.s.settimeout(300); w.js(f"window.W3={json.dumps(W)};window.HR=GRID.LAS.map(l=>l.y);1")
        for c in A[part::parts]:
            for p in PO+(["stand_front","dash_to"] if c in("fox","marth") else []):
                f=f"more/{c}.{p}.npy"
                if os.path.exists(f): continue
                np.save(f,np.frombuffer(base64.b64decode(w.js(f"(async()=>GRID.b64(await COVER.lasers('{c}','{p}',HR,W3,[0,12,24,36],0)))()")),dtype="<f4").reshape(47,-1))
            w.js(f"self.SS&&delete SS['{c}'];1"); print(part,c,round(time.time()-T),flush=True)
    finally: end()

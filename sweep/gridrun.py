# equal-weight tables, one character and posture at a time; saves as it goes so it can be stopped and resumed
import cdplib; from cdplib import *; import numpy as np
cdplib.PAGE="file:///"+SP.replace("\\","/")+"/sweep/page.html"
part,parts=int(sys.argv[2]),int(sys.argv[3]); A=sorted(json.load(open("attrs.json"))); os.makedirs("grid",exist_ok=True); T=time.time()
POST="stand_front stand_back crouch_front crouch_back crouch_down stand_up walk_slow_to walk_mid_to walk_fast_to walk_slow_away walk_mid_away walk_fast_away turn_to_face turn_away landing_front landing_back dash_to dash_away run_to run_away teeter_front teeter_back".split()
try:
    w=start(); w.s.settimeout(180)
    for c in A[part::parts]:
        for p in POST:
            f=f"grid/{c}.{p}.npy"
            if os.path.exists(f): continue
            b=json.loads(w.js(f"(async()=>{{ const g=await GRID.grid('{c}','{p}'); return JSON.stringify([g.n,GRID.b64(g.out)]) }})()"))
            np.save(f,np.frombuffer(base64.b64decode(b[1]),dtype="<f4").reshape(47,-1).astype("f4"))
        w.js(f"self.SS&&delete SS['{c}'];1"); print(part,c,round(time.time()-T),flush=True)
finally: end()

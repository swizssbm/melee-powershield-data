# window at every height for level lasers (Falco's and Fox's), full shield and three smaller ones
import cdplib; from cdplib import *; import numpy as np
cdplib.PAGE="file:///"+SP.replace("\\","/")+"/sweep/page.html"
part,parts=int(sys.argv[2]),int(sys.argv[3]); A=sorted(json.load(open("attrs.json"))); os.makedirs("hts",exist_ok=True); T=time.time(); P=["stand_front","crouch_front","dash_to","dash_away","run_to","run_away"]; H=[round(.5+i*.5,1) for i in range(60)]; TT=["digital","zps","adt49","adt94"]
try:
    w=start(); w.s.settimeout(250)
    for c in A[part::parts]:
        for fox,hp in [(a,b) for a in (0,1) for b in (50,40,30,20)]:
            f=f"hts/{c}.{'fox' if fox else 'falco'}.{hp}.npy"
            if os.path.exists(f): continue
            b=w.js(f"(async()=>GRID.b64(await MATCH.heights('{c}',{json.dumps(P)},{json.dumps(H)},{json.dumps(TT)},{hp},{fox})))()"); np.save(f,np.frombuffer(base64.b64decode(b),dtype="<f4").reshape(6,60,4))
        w.js(f"self.SS&&delete SS['{c}'];1"); print(part,c,round(time.time()-T),flush=True)
finally: end()

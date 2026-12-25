import cdplib; from cdplib import *; import numpy as np
cdplib.PAGE="file:///"+SP.replace("\\","/")+"/sweep/page.html"
part,parts=int(sys.argv[2]),int(sys.argv[3]); A=sorted(json.load(open("attrs.json"))); A=sys.argv[4].split(",") if len(sys.argv)>4 else A; Q=json.load(open("slide.json")); os.makedirs("sld",exist_ok=True); T=time.time(); PO=["stand_front","crouch_front","dash_to","dash_away","run_to","run_away"]
try:
    w=start(); w.s.settimeout(250); w.js("window.ROWS="+json.dumps(Q)+";1")
    for c in A[part::parts]:
        for p in PO:
            f=f"sld/{c}.{p}.npy"
            if os.path.exists(f): continue
            np.save(f,np.frombuffer(base64.b64decode(w.js(f"(async()=>GRID.b64(await ARCS.slides('{c}','{p}',ROWS)))()")),dtype="<f4").reshape(-1,29))
        w.js(f"self.SS&&delete SS['{c}'];1"); print(part,c,round(time.time()-T),flush=True)
finally: end()

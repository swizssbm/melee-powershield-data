import cdplib; from cdplib import *; import numpy as np
cdplib.PAGE="file:///"+SP.replace("\\","/")+"/sweep/page.html"
part,parts=int(sys.argv[2]),int(sys.argv[3]); A=sorted(json.load(open("attrs.json"))); R=json.load(open("match54.json")); K=("s","id","fr","face","w","sx","sy","psx","hp","y","dn","from"); Q=[{k:r[k] for k in K} for r in R]; os.makedirs("match54",exist_ok=True); T=time.time()
try:
    w=start(); w.s.settimeout(200); w.js("window.ROWS="+json.dumps(Q)+";1")
    for c in A[part::parts]:
        if os.path.exists(f"match54/{c}.npy"): continue
        b=w.js(f"(async()=>GRID.b64(await MATCH.match('{c}',ROWS,true)))()"); np.save(f"match54/{c}.npy",np.frombuffer(base64.b64decode(b),dtype="<f4").reshape(len(Q),19)); w.js(f"self.SS&&delete SS['{c}'];1"); print(part,c,round(time.time()-T),flush=True)
finally: end()

import cdplib; from cdplib import *; import numpy as np
cdplib.PAGE="file:///"+SP.replace("\\","/")+"/sweep/page.html"
part,parts=int(sys.argv[2]),int(sys.argv[3]); A=sorted(json.load(open("attrs.json"))); A=A if len(sys.argv)<5 else sys.argv[4].split(","); R=json.load(open("arcrows.json")); lim=int(sys.argv[5]) if len(sys.argv)>5 else len(R); K=("s","id","fr","face","w","sx","sy","psx","hp","dn","dmg","f"); Q=[{k:r[k] for k in K} for r in R[:lim]]; os.makedirs("arcm",exist_ok=True); T=time.time()
try:
    w=start(); w.s.settimeout(250); w.js("window.ROWS="+json.dumps(Q)+";1")
    for c in A[part::parts]:
        if os.path.exists(f"arcm/{c}.npy") and lim==len(R): continue
        o=[]
        for k in range(0,len(Q),700): o.append(np.frombuffer(base64.b64decode(w.js(f"(async()=>GRID.b64(await ARCS.arcs('{c}',ROWS.slice({k},{k+700}))))()")),dtype="<f4").reshape(-1,19))
        o=np.concatenate(o); print(part,c,len(o),np.round(o[:,[0,1,3,11]].mean(0),3),round(time.time()-T),flush=True)
        if lim==len(R): np.save(f"arcm/{c}.npy",o)
finally: end()

# the ranked moments played out by all 25 characters with every technique, from their recorded frames, like realrun.py. usage: rkreal.py <port> <part> <parts> low -> rkreal/<part of rkq>_<character>.npy. Resumes
import sys; part,parts=int(sys.argv[2]),int(sys.argv[3])
import cdplib,glob; from cdplib import *; import numpy as np
cdplib.PAGE="file:///"+os.getcwd().replace("\\","/")+"/page.html"; A=sorted(json.load(open("attrs.json"))); D=os.environ.get("OUTDIR","rkreal"); QD=os.environ.get("QDIR","rkq"); os.makedirs(D,exist_ok=True); T=time.time(); K=len(glob.glob(QD+"/*.json"))
try:
    w=start(); w.s.settimeout(280); w.js("window.KIN="+open("kin.json").read()+";1")
    for k in range(K):
        mine=[c for c in A[part::parts] if not os.path.exists(f"{D}/{k}_{c}.npy")]
        if not mine: continue
        Q=json.load(open(f"{QD}/{k}.json")); w.js("window.ROWS=[];1")
        for a in range(0,len(Q),1500): w.js("ROWS.push(..."+json.dumps(Q[a:a+1500])+");ROWS.length")
        for c in mine:
            o=np.concatenate([np.frombuffer(base64.b64decode(w.js(f"(async()=>GRID.b64(await REAL.run('{c}',ROWS.slice({a},{a+4000}),KIN)))()")),dtype="<f4").reshape(-1,19) for a in range(0,len(Q),4000)]); w.js(f"SS['{c}']=null;delete SS['{c}'];delete PSD.chars['{c}'];PSD.more&&delete PSD.more['{c}'];1"); assert len(o)==len(Q); np.save(f"{D}/{k}_{c}.tmp.npy",o); os.replace(f"{D}/{k}_{c}.tmp.npy",f"{D}/{k}_{c}.npy")
        print(part,"set",k,"of",K,len(Q),"no answer",int(np.isnan(o[:,0]).sum()),np.round(np.nanmean(o,0)[[0,1,3,11]],3),round(time.time()-T),flush=True)
finally: end()

# every moment with a player name at 12 shield healths. usage: nwhealth.py <port> <part> <parts> low -> nwh/<part of rkq>_<character>.npy (resumes), then nwhealth.py join -> health/<character>.npy in the order of all2.pkl
import sys,json,glob,os; import numpy as np
if sys.argv[1]=="join":
    A=sorted(json.load(open("attrs.json"))); K=len(json.load(open("rkq_from.json"))); r=np.load("rows.npy"); os.makedirs("health",exist_ok=True)
    for c in A: np.save(f"health/{c}.npy",np.concatenate([np.load(f"nwh/{k}_{c}.npy") for k in range(K)])[r])
    print("joined",len(r)); sys.exit()
part,parts=int(sys.argv[2]),int(sys.argv[3]); import cdplib; from cdplib import *
cdplib.PAGE="file:///"+os.getcwd().replace("\\","/")+"/page.html"; A=sorted(json.load(open("attrs.json"))); os.makedirs("nwh",exist_ok=True); T=time.time(); K=len(glob.glob("rkq/*.json")); HP=list(range(60,0,-5))
try:
    w=start(); w.s.settimeout(280); w.js("window.KIN="+open("kin.json").read()+";1")
    for k in range(K):
        mine=[c for c in A[part::parts] if not os.path.exists(f"nwh/{k}_{c}.npy")]
        if not mine: continue
        Q=json.load(open(f"rkq/{k}.json")); w.js("window.ROWS=[];1")
        for a in range(0,len(Q),1500): w.js("ROWS.push(..."+json.dumps(Q[a:a+1500])+");ROWS.length")
        for c in mine:
            t=time.time(); o=np.concatenate([np.frombuffer(base64.b64decode(w.js(f"(async()=>GRID.b64(await REAL.healths('{c}',ROWS.slice({a},{a+1000}),KIN,{HP},ARCS.TT)))()")),dtype="<f4").reshape(-1,12,19) for a in range(0,len(Q),1000)]); w.js(f"SS['{c}']=null;delete SS['{c}'];delete PSD.chars['{c}'];PSD.more&&delete PSD.more['{c}'];1"); assert len(o)==len(Q); np.save(f"nwh/{k}_{c}.tmp.npy",o.astype("f2")); os.replace(f"nwh/{k}_{c}.tmp.npy",f"nwh/{k}_{c}.npy"); print(part,k,"of",K,c,len(Q),"ZPS",np.round(np.nanmean(o[:,:,1],0),2).tolist()[::4],round(time.time()-t,1),round(time.time()-T),flush=True)
finally: end()

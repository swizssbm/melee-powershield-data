# ranked moments at 12 shield healths, like healthrun.py: a sample. 13,000 of the likely presses against anything but Falco's lasers, 1,950 of the unlikely ones, and <n> presses against Falco's lasers. Matches between two different ranks are drawn apart from the others, in proportion. usage: rkhealth.py pick <n>, then rkhealth.py <port> <part> 3 low -> rkhealth/<batch>_<character>.npy. Resumes
import sys,json,glob,os,numpy as np
if sys.argv[1]=="pick":
    import pandas as pd; R=pd.read_pickle("rk_final.pkl"); keep=np.load("rk_rows.npz")["keep"]; n=int(sys.argv[2]); rng=np.random.default_rng(9); cls=np.full(len(R),-1); p=R.p.to_numpy(); k=R.kind.to_numpy(); ok=np.round(p*200)>=1; mix=(R["rank"]!=R.arank).to_numpy(); share=[]
    for i,m in ((np.flatnonzero(ok&(k!=55)&(p>=.1)),13000),(np.flatnonzero(ok&(k!=55)&(p<.1)),1950),(np.flatnonzero(ok&(k==55)),n)): 
        for x in (i[~mix[i]],i[mix[i]]): j=rng.choice(x,min(round(m*len(x)/len(i)),len(x)),replace=False); cls[j]=len(share); share.append(len(x)/len(j))
    ix=np.flatnonzero(cls>=0); Q=[]; at=keep[ix]
    fr=json.load(open("rkq_from.json"))+[10**9]
    for k in range(len(fr)-1):
        q=json.load(open(f"rkq/{k}.json")); Q+=[{x:v for x,v in q[a-fr[k]].items() if x not in("pt","press","v")} for a in at[(at>=fr[k])&(at<fr[k+1])]]
    os.makedirs("rkhq",exist_ok=True); [os.remove(f) for f in glob.glob("rkhq/*.json")+glob.glob("rkhealth/*.npy")] # answers for an older sample have the same file names and must not be kept
    for b in range(0,len(Q),5000): json.dump(Q[b:b+5000],open(f"rkhq/{b//5000}.json","w"))
    np.savez("rk_health_rows.npz",ix=ix,cls=cls[ix],share=share,w=np.array(share)[cls[ix]]); print(len(ix),"of",len(R),"share",share,np.bincount(cls[ix]).tolist()); sys.exit()
part,parts=int(sys.argv[2]),int(sys.argv[3])
import cdplib; from cdplib import *
cdplib.PAGE="file:///"+os.getcwd().replace("\\","/")+"/page.html"; A=sorted(json.load(open("attrs.json"))); os.makedirs("rkhealth",exist_ok=True); T=time.time(); HP=list(range(60,0,-5)); K=len(glob.glob("rkhq/*.json"))
try:
    w=start(); w.s.settimeout(280); w.js("window.KIN="+open("kin.json").read()+";1")
    for k in range(K):
        mine=[c for c in A[part::parts] if not os.path.exists(f"rkhealth/{k}_{c}.npy")]
        if not mine: continue
        Q=json.load(open(f"rkhq/{k}.json")); w.js("window.ROWS=[];1")
        for a in range(0,len(Q),1500): w.js("ROWS.push(..."+json.dumps(Q[a:a+1500])+");ROWS.length")
        for c in mine:
            o=np.concatenate([np.frombuffer(base64.b64decode(w.js(f"(async()=>GRID.b64(await REAL.healths('{c}',ROWS.slice({a},{a+1000}),KIN,{HP},ARCS.TT)))()")),dtype="<f4").reshape(-1,12,19) for a in range(0,len(Q),1000)]); w.js(f"SS['{c}']=null;delete SS['{c}'];delete PSD.chars['{c}'];PSD.more&&delete PSD.more['{c}'];1"); np.save(f"rkhealth/{k}_{c}.tmp.npy",o.astype("f2")); os.replace(f"rkhealth/{k}_{c}.tmp.npy",f"rkhealth/{k}_{c}.npy")
        print(part,"set",k,"of",K,len(Q),round(time.time()-T),flush=True)
finally: end()

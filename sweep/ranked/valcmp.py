# the new way of collecting moments against the old one, on the same games of the user's own folder: the inputs of the simulation, then the frames it gives for a few characters
import sys; part=int(sys.argv[2])
import cdplib,glob; from cdplib import *; import numpy as np,pandas as pd
cdplib.PAGE="file:///"+os.getcwd().replace("\\","/")+"/page.html"; a=pd.read_pickle("../idea/all2.pkl"); V=np.load("../idea/all.npy",mmap_mode="r"); C=sorted(json.load(open("attrs.json"))); F={os.path.basename(p) for p in json.load(open("../rk/files_val.json"))}
Q=[];M=[]
for p in (0,1):
    m=pd.read_pickle(f"rows/val_{p}/moments.pkl"); M.append(m); [Q.extend(json.load(open(f"rows/val_{p}/rkq/{i}.json"))) for i in range(len(glob.glob(f"rows/val_{p}/rkq/*.json")))]
m=pd.concat(M,ignore_index=True); N={(f,n,w):i for i,(f,n,w) in enumerate(zip(m.file,m.n,m.who))}; O=[(i,N.get((f,n,w))) for i,(f,n,w,s) in enumerate(zip(a.file,a.n,a.who,a.src)) if s=="own" and f in F]; hit=[(i,j) for i,j in O if j is not None]; print("old moments in these games",len(O),"found again",len(hit),"new moments",len(m)); A=a.iloc[[i for i,_ in hit]].reset_index(drop=True); B=m.iloc[[j for _,j in hit]].reset_index(drop=True)
for c in ("set_","kind","own","s","press","v"): print(c,"same",(A[c]==B[c]).sum(),end=" | ")
for c in ("fr","face","w","sx","hp","y"): print(c,"largest gap",round(float(np.nanmax(abs(A[c].astype(float)-B[c].astype(float)))),4),end=" | ")
if part==0: print("\nmissing",[(a.file[i],a.n[i],a.kind[i],a.p[i]) for i,j in O if j is None][:8])
try:
    w=start(); w.s.settimeout(200); w.js("window.KIN="+open("kin.json").read()+";window.ROWS=[];1"); q=[Q[j] for _,j in hit]
    for x in range(0,len(q),1000): w.js("ROWS.push(..."+json.dumps(q[x:x+1000])+");1")
    for c in ("marth","fox","samus","sheik"): o=np.frombuffer(base64.b64decode(w.js(f"(async()=>GRID.b64(await REAL.run('{c}',ROWS,KIN)))()")),dtype="<f4").reshape(-1,19); e=abs(o-V[C.index(c)][[i for i,_ in hit]]); print("\n",c,"largest difference in frames",round(float(np.nanmax(e)),4),"moments that differ by more than .01:",int((e.max(1)>.01).sum()),end="")
finally: end()

import sys; part,parts,src=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
import cdplib; from cdplib import *; import zipfile
cdplib.PAGE="file:///"+SP.replace("\\","/")+"/sweep/page.html"
D=os.environ.get("PS_REPLAYS",".")+"\\"; out=[]; T=time.time(); tmp=SP+f"\\sweep\\tmp_{src}_{part}{os.environ.get("TAG","")}"; os.makedirs(tmp,exist_ok=True)
if src=="own":
    import pandas as pd; R=json.load(open(SP+r"\out\allfiles.json")); by={}
    for r in R: by.setdefault(os.path.basename(r.replace("/","\\")),r)
    A=pd.read_csv(HOME+r"\data\powershield_attempts.csv",encoding="utf-8-sig"); L=[D+by[n].replace("/","\\") for n in A.replay.unique() if n in by][part::parts]
else: L=__import__("zlist").ZL(); L=[(i,r) for i,r in enumerate(L)]; ab=os.environ.get('REPLAYS'); L=(L[slice(*[int(x) for x in ab.split('-')])] if ab else L)[part::parts]
try:
    w=start(); w.s.settimeout(250); w.js(open("collect.js").read()+";1")
    for k in range(0,len(L),20):
        B=L[k:k+20]
        if src=="zip":
            Q=[]
            for i,r in B:
                p=tmp+f"\\z{i:05d}.slp"
                with zipfile.ZipFile(r[0]) as z: open(p,"wb").write(z.read(r[1]))
                Q.append(p)
            B=Q
        files(w,B); out+=json.loads(w.js("grabAll()"))
        if src=="zip":
            for p in B: os.remove(p)
        if (k//20)%10==0: print(part,k,len(L),len(out),round(time.time()-T),flush=True)
    json.dump([out,json.loads(w.js("launches()"))],open(f"sit_{src}_{os.environ.get("TAG",part)}.json","w")); print(part,"done",len(out),round(time.time()-T))
finally: end()
os.rmdir(tmp)

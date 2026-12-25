import sys; part,parts,src,cap=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],int(sys.argv[5])
import cdplib,random; from cdplib import *; import zipfile
cdplib.PAGE="file:///"+SP.replace("\\","/")+"/sweep/page.html"; D=os.environ.get("PS_REPLAYS",".")+"\\"; T=time.time(); out=[]; games=0; tmp=SP+f"\\sweep\\tmp4_{src}_{part}{os.environ.get("TAG","")}"; os.makedirs(tmp,exist_ok=True)
L=json.load(open(SP+r"\out\allfiles.json")) if src=="own" else json.load(open(os.environ.get("ZIPS","zips2.json"))); random.Random(7).shuffle(L); L=(L[:cap] if cap else L)[part::parts]
if src=="zip": L=list(enumerate(L))
try:
    w=start(); w.s.settimeout(250); w.js(open("zipz.js").read()); w.js("window.LOADR=async c=>(await SW.load(c)).R;1")
    for k in range(0,len(L),20):
        B=L[k:k+20]
        if src=="zip":
            Q=[]
            for i,r in B:
                p=tmp+f"\\z{i:05d}_{part}.slp"
                with zipfile.ZipFile(r[0]) as z: open(p,"wb").write(z.read(r[1]))
                Q.append(p)
        else: Q=[D+r.replace("/","\\") for r in B]
        files(w,Q); o=json.loads(w.js("ZZ()"))
        if src=="zip":
            nm={os.path.basename(p):os.path.basename(r[0])+"|"+r[1] for p,(i,r) in zip(Q,B)}
            for x in o: x[0]=nm[x[0]]
            for p in Q: os.remove(p)
        out+=o
        if (k//20)%10==0: print(part,k,len(L),games,len(out),round(time.time()-T),flush=True)
    json.dump([games,out],open(f"zz_{src}_{os.environ.get("TAG",part)}{'_s' if cap else ''}.json","w")); print(part,"done",games,len(out),round(time.time()-T))
finally: end()
os.rmdir(tmp)

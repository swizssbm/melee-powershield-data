# usage: rkall.py <port> <part> <parts> <name>. FILES = json list of full paths. Appends one compressed line per 16 games to scan/<name>_<part>.bin, so a stopped run goes on where it was
import sys; part,parts,name=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
import cdplib,zlib; from cdplib import *
cdplib.PAGE="file:///"+os.getcwd().replace("\\","/")+"/page.html"; T=time.time(); L=[p.replace("/","\\") for p in json.load(open(os.environ["FILES"]))][part::parts]; os.makedirs("scan",exist_ok=True); O=f"scan/{name}_{part}.bin"; B=16; done=set(); lim=float(os.environ.get("LIMIT","1e9"))
if os.path.exists(O):
    b=open(O,"rb").read(); o=0
    while o+8<=len(b):
        k,n=struct.unpack("<II",b[o:o+8])
        if o+8+n>len(b): break
        done.add(k); o+=8+n
    if o<len(b): open(O,"r+b").truncate(o)
rd=lambda f:open(f,encoding="utf-8").read(); ms=np=None; tot=[0,0,0]
def boot():
    w=start(); w.s.settimeout(280); w.js("window.GEO="+rd("shield_geo.json")+";1")
    for k,f in ((1,"press.js"),(2,"press2.js"),(3,"press3.js")): w.js("(()=>{"+rd(f).rstrip().removesuffix("1")+f"; window.P{k}=window.PR }})();1")
    for f in ("rkz.js","collect.js","collect2.js","hist.js","when.js","rkall.js"): w.js(rd(f)+"\n;1")
    return w
try:
    w=boot()
    for k in range(0,len(L),B):
        if k in done: continue
        if time.time()-T>lim: print("time is up at",k); break
        files(w,L[k:k+B]); s=w.js("RKALL()"); z=zlib.compress(s.encode(),6)
        with open(O,"ab") as f: f.write(struct.pack("<II",k,len(z))+z)
        r=json.loads(s); tot[0]+=r["games"]; tot[1]+=len(r["pr"]); tot[2]+=len(r["h"]); ms=[a+b for a,b in zip(ms,r["ms"])] if ms else r["ms"]
        if (k//B)%25==0: print(part,k,len(L),tot,"gone",r["gone"],[round(x/1000) for x in ms],round(time.time()-T),flush=True)
    print(part,"done",tot,[round(x/1000) for x in ms or []],round(time.time()-T))
finally: end()

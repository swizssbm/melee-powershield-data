# usage: press23.py <port> <part> <parts> 2|3 [low]. 2 = presses the projectile flies past (press2.js, tx_*.json), 3 = everything but lasers (press3.js, ts_*.json)
import sys; part,parts,wh=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
import cdplib; from cdplib import *; import zipfile
def LIST():
    from prload import load
    from rule import SLOW
    d=load(); q=d[(d.up==1)&d.how.isin(["hit","blocked","bounced","reflected"])]; q=q[q.tb.isna()] if wh=="2" else q[q.kind.isin(SLOW)&(q.press!="buf")&(q.tb.where(q.tb.notna(),q.j)<16)]; by={}
    for r in json.load(open(os.environ.get("PS_LIST",SP+r"\out\allfiles.json"))): by.setdefault(os.path.basename(r.replace("/","\\")),r)
    Z={os.path.basename(z[0])+"|"+z[1]:(z[0],z[1]) for z in __import__("zlist").ZL()}; return [["own",by[f]] for f in sorted(set(q[q.src=="own"].f))]+[["zip",f,*Z[f]] for f in sorted(set(q[q.src=="zip"].f))]
cdplib.PAGE="file:///"+os.getcwd().replace("\\","/")+"/page.html"; D=os.environ.get("PS_REPLAYS",".")+"\\"; T=time.time(); out=[]; tmp=os.getcwd()+f"\\tmpx_{wh}_{part}"; os.makedirs(tmp,exist_ok=True); L=LIST()[part::parts]; zf={}
try:
    w=start(); w.s.settimeout(250); w.js(("window.GEO="+open("shield_geo.json").read()+";" if wh=="3" else "")+open(f"press{wh}.js",encoding="utf-8").read())
    for k in range(0,len(L),20):
        Q=[]; nm={}; made=[]
        for a,r in enumerate(L[k:k+20]):
            if r[0]=="own": Q.append(D+r[1].replace("/","\\"))
            else:
                p=tmp+f"\\z{k+a:05d}_{part}.slp"
                if r[2] not in zf: zf.clear(); zf[r[2]]=zipfile.ZipFile(r[2])
                open(p,"wb").write(zf[r[2]].read(r[3])); nm[os.path.basename(p)]=r[1]; Q.append(p); made.append(p)
        files(w,Q); a,o=json.loads(w.js("PR()"))
        for x in o: x[0]=nm.get(x[0],x[0])
        for p in made: os.remove(p)
        out+=o
        if (k//20)%10==0: print(part,k,len(L),len(out),round(time.time()-T),flush=True)
    json.dump(out,open(f"{'tx' if wh=='2' else 'ts'}_{part}.json","w")); print(part,"done",len(out),round(time.time()-T))
finally: end()
os.rmdir(tmp)

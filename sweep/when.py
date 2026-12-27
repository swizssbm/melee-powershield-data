# every real press in all2.pkl again with the exact simulator, on every frame from 10 before to 14 after the real one and with the four techniques (idea 10). -> exact_<part>.json
# usage: when.py <port> <part> <parts> low [try=<batches>]. PS_LIST = allfiles.json. Resumes: finished batches are kept in exact_<part>.jsonl
import sys; part,parts=int(sys.argv[2]),int(sys.argv[3]); TRY=next((int(a[4:]) for a in sys.argv if a.startswith("try=")),0)
import cdplib; from cdplib import *; import zipfile,pandas as pd; from zlist import ZL; from sit import SL as SLUG
cdplib.PAGE="file:///"+os.getcwd().replace("\\","/")+"/page.html"; D=os.environ.get("PS_REPLAYS",".")+"\\"; T=time.time()
by={}
for r in json.load(open(os.environ["PS_LIST"])): by.setdefault(os.path.basename(r.replace("/","\\")),r)
Z=ZL(); want={}; ix={w:i for i,w in enumerate(SLUG)}
for f,n,w,s in zip(*[pd.read_pickle("all2.pkl")[c] for c in ("file","n","who","src")]): want.setdefault((s,f),set()).add(f"{int(n)}|{ix[w]}")
L=sorted(want)[part::parts]; tmp=os.getcwd()+f"\\tw_{part}"; os.makedirs(tmp,exist_ok=True); zf={}; J=f"exact_{part}.jsonl"; done={json.loads(x)["k"] for x in open(J)} if os.path.exists(J) and not TRY else set(); n=0
try:
    w=start(); w.s.settimeout(280); w.js(open("when.js",encoding="utf-8").read())
    for b,k in enumerate(range(0,len(L),12)):
        if k in done: continue
        if TRY and b>=TRY: break
        Q=[]; made=[]
        for s,f in L[k:k+12]:
            if s=="own": Q.append(D+by[f].replace("/","\\"))
            else:
                z=Z[int(f[1:6])]; p=tmp+"\\"+f
                if z[0] not in zf: zf.clear(); zf[z[0]]=zipfile.ZipFile(z[0])
                open(p,"wb").write(zf[z[0]].read(z[1])); Q.append(p); made.append(p)
        files(w,Q); o=json.loads(w.js(f"WHEN({json.dumps({f:sorted(want[(s,f)]) for s,f in L[k:k+12]})},-10,14)")); n+=len(o)
        if not TRY: open(J,"a").write(json.dumps(dict(k=k,o=o))+"\n")
        for p in made: os.remove(p)
        if b%20==0 or TRY: print(part,k,len(L),n,round(time.time()-T),flush=True)
finally: end()
if TRY: print(json.dumps(o)[:700])
else: json.dump([x for q in open(J) for x in json.loads(q)["o"]],open(f"exact_{part}.json","w")); print(part,"done",n,round(time.time()-T))
os.rmdir(tmp)

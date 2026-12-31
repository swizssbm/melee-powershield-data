# every real press at a Falco laser on the data site: which presses catch which of the 49 timings, for every way to drift. cov.py <port> <part> <parts> low
import sys; part,parts=int(sys.argv[2]),int(sys.argv[3]); import cdplib,zipfile,re,base64; from cdplib import *
import pandas as pd
HOME=HOME; P_=os.path.dirname(os.path.dirname(HOME)); cdplib.PAGE="file:///"+os.getcwd().replace("\\","/")+"/page.html"; T=time.time(); LIM=int(os.environ.get("LIM","0"))
d=pd.read_csv(HOME+"\\data\\sweep\\real_situations.csv"); d=d[d.kind==55]; W={}
for i,f,n,q in zip(d.index,d.file,d.n,d.port): W.setdefault(f,[]).append((int(n),int(q)-1,int(i)))
where={}
for h in json.load(open("games.json")): where.setdefault("cs_"+re.sub(r"[ ()]","_",os.path.basename(h["f"])),(h["z"],h["f"]))
Z=[r[:2] for f in ("zips2.json","zips3.json") for r in sorted(json.load(open(f)))]; CO=P_+"\\Cody Schwab Slippi Replays 2025-2026\\"
where={b:(CO+z,f) for b,(z,f) in where.items()}; where.update({f"z{i:05d}.slp":(z,n) for i,(z,n) in enumerate(Z)})
L=sorted(W,key=lambda f:(where.get(f,("",f)),f)); L=L[part::parts]; L=L[:LIM] if LIM else L
tmp=os.getcwd()+f"\\t{part}"; os.makedirs(tmp,exist_ok=True); op={}; O=[]
JS="""(async()=>{ const W=%s,o=[],C=PSCOVER,SX=window.SX||(window.SX={}),b64=a=>{ let s=''; const u=new Uint8Array(a.buffer,a.byteOffset,a.byteLength); for(let i=0;i<u.length;i+=8192) s+=String.fromCharCode(...u.subarray(i,i+8192)); return btoa(s) }; for(const f of document.querySelector('#files').files){ const g=new SLP.Game(await f.arrayBuffer()),want=new Map(W[f.name].map(w=>[w[0]+'|'+w[1],w[2]])); const sh=new Map(PSHOTS.shots(g).map(s=>[s.t,s])); for(const a of SLP.attempts(g)){ const id=want.get(a.n+'|'+a.i); if(id===undefined) continue; want.delete(a.n+'|'+a.i); const e=PSO.late(g,a); if(e) a.real=e; const s=sh.get(a.real.t); if(!s||s.d!==a.i){ o.push([id,s?'other':'noshot']); continue } const c=C.situation(g,s,a.n,a.real.j); if(c.why){ o.push([id,c.why]); continue } const S=SX[s.c]||(SX[s.c]=await SW.load(s.c)); S.place(0); const v=C.cover(S,c); if(!v){ o.push([id,'pose']); continue } o.push([id,'',b64(v.p),b64(v.m),b64(v.hit),c.X.map(b64),c.p,+c.gap.toFixed(2),c.own,s.c,a.kind,a.v,a.real.type,a.real.j,c.o.f,+c.o.gv.toFixed(3),+c.o.s(0).toFixed(3),c.o.face]) } for(const [,id] of want) o.push([id,'nopress']) } return JSON.stringify(o) })()"""
try:
    w=start(); w.s.settimeout(100)
    for k in range(0,len(L),20):
        F=[]
        for b in L[k:k+20]:
            z,f=where[b]
            if z not in op: op.clear(); op[z]=zipfile.ZipFile(z)
            p=tmp+"\\"+b; open(p,"wb").write(op[z].read(f)); F.append(p)
        files(w,F); O+=json.loads(w.js(JS%json.dumps({b:W[b] for b in L[k:k+20]}))); [os.remove(p) for p in F if p.startswith(tmp)]
    json.dump(O,open(f"{os.environ.get('OUT','cov')}_{part}.json","w")); print(part,len(L),"games",len(O),"presses",sum(not r[1] for r in O),"used",round(time.time()-T),"s",flush=True)
finally: end()

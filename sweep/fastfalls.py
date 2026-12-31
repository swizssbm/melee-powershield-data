# When Falco fast fell on every short hop laser somebody shielded against, for the presses of the real replays page that have a replay here (Cody Schwab's folder and the tournament sets). The ranked replays are gone.
# usage: fastfalls.py <port> <part> <parts> low, three at a time, in the working folder of drift/cov.py (page.html, games.json, zips2.json, zips3.json). Then fastfalls.py join <melee-ps folder> writes data/sweep/falco_fast_falls.csv, and laserheights.py puts it into the page's data
import sys,os,json
if sys.argv[1]=="join":
    import pandas as pd; D=sys.argv[2]; O=[r for i in range(3) for r in json.load(open(f"falls_{i}.json"))]; d=pd.read_csv(D+"/data/sweep/real_situations.csv"); q=pd.DataFrame([r for r in O if len(r)>2],columns=["ix","b","ff","fi","h","y","shot"]).set_index("ix").sort_index(); assert q.index.is_unique
    e=d.loc[q.index,["file","n","port"]].assign(laser_height=q.y.round(4),b_frame=q.b,stick_down_frame=q.fi,fast_fall_frame=q.ff); e.to_csv(D+"/data/sweep/falco_fast_falls.csv",index=False,lineterminator="\n"); print(len(O),"presses at Falco's lasers,",len(q),"at a short hop laser of a normal height,",(q.ff>0).sum(),"with a fast fall,",((q.ff>0)&(q.ff<=q.b+11)).sum(),"of them before the laser came out"); sys.exit()
part,parts=int(sys.argv[2]),int(sys.argv[3]); import cdplib,zipfile,re; from cdplib import *
import pandas as pd
HOME=HOME; P_=os.path.dirname(os.path.dirname(HOME)); cdplib.PAGE="file:///"+os.getcwd().replace("\\","/")+"/falls.html"; T=time.time()
src=lambda f:"file:///"+HOME.replace("\\","/").replace(" ","%20")+"/simulator/"+f
open("falls.html","w").write("<!doctype html><meta charset=utf-8><input type=file id=files multiple>"+"".join(f'<script src="{src(f)}"></script>' for f in ("js/engine.js","js/sim.js","js/trial.js","data/common.js","js/heights.js","js/items.js","js/mods.js","js/slp.js","js/likely.js","js/shots.js"))) if part==0 or not os.path.exists("falls.html") else 0
d=pd.read_csv(HOME+"\\data\\sweep\\real_situations.csv"); d=d[d.kind==55]; W={}
for i,f,n,q in zip(d.index,d.file,d.n,d.port): W.setdefault(f,[]).append((int(n),int(q)-1,int(i)))
where={}
for h in json.load(open("games.json")): where.setdefault("cs_"+re.sub(r"[ ()]","_",os.path.basename(h["f"])),(h["z"],h["f"]))
Z=[r[:2] for f in ("zips2.json","zips3.json") for r in sorted(json.load(open(f)))]; CO=P_+"\\Cody Schwab Slippi Replays 2025-2026\\"
where={b:(CO+z,f) for b,(z,f) in where.items()}; where.update({f"z{i:05d}.slp":(z,n) for i,(z,n) in enumerate(Z)})
L=sorted(W,key=lambda f:(where.get(f,("",f)),f))[part::parts]; tmp=os.getcwd()+f"\\t{part}"; os.makedirs(tmp,exist_ok=True); op={}; O=[]; lost=0
JS="""(async()=>{ const W=%s,o=[]; for(const f of document.querySelector('#files').files){ const g=new SLP.Game(await f.arrayBuffer()),want=new Map(W[f.name].map(w=>[w[0]+'|'+w[1],w[2]])),sh=new Map(PSHOTS.shots(g).map(s=>[s.t,s])); for(const a of SLP.attempts(g)){ const id=want.get(a.n+'|'+a.i); if(id===undefined) continue; want.delete(a.n+'|'+a.i); const e=PSO.late(g,a); if(e) a.real=e; const s=sh.get(a.real.t); o.push(s&&s.h&&s.d===a.i?[id,s.b,s.ff,s.fi,s.h,s.y,s.n]:[id,s?'height':'no shot']) } for(const [,id] of want) o.push([id,'no press']) } return JSON.stringify(o) })()"""
try:
    w=start(); w.s.settimeout(100)
    for k in range(0,len(L),40):
        F=[]
        for b in L[k:k+40]:
            if b not in where: lost+=1; continue
            z,f=where[b]
            if z not in op: op.clear(); op[z]=zipfile.ZipFile(z)
            p=tmp+"\\"+b; open(p,"wb").write(op[z].read(f)); F.append(p)
        files(w,F); O+=json.loads(w.js(JS%json.dumps({b:W[b] for b in L[k:k+40]}))); [os.remove(p) for p in F]
    json.dump(O,open(f"falls_{part}.json","w")); print(part,len(L),"games",lost,"not found",len(O),"presses",sum(len(r)>2 for r in O),"used",round(time.time()-T),"s",flush=True)
finally: end()

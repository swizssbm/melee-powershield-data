"""The fast simulator against what really happened, for every real press in hist_*.json (hist.py): does the press reflect, yes or no?
Three ways: "old" = one still frame before the press (situations.js), "new" = the recorded frames (real.js), "other" = the recorded moves handed over as if to another character, which is what the site's numbers use.
usage: realcheck.py <port> <part> 3 low, for parts 0 to 2 at once, then realcheck.py sum"""
import sys
if sys.argv[1]!="sum":
    import cdplib; from cdplib import *; from sit import SL
    part,parts=int(sys.argv[2]),int(sys.argv[3]); cdplib.PAGE="file:///"+os.getcwd().replace("\\","/")+"/page.html"
else: import json; from sit import SL
def load():
    H={(r["f"],r["n"],SL[r["ch"]]):r for p in range(4) for r in json.load(open(f"hist_{p}.json"))}; S={}
    for f in ("match55.json","x55.json","real55.json","match54.json","x54.json","arcrows.json","xarc.json"):
        for r in json.load(open(f)): S.setdefault((r["file"],r["n"],r["who"]),r)
    return [(k,H[k],S[k]) for k in sorted(H) if k in S and H[k]["type"] in ("reflected","blocked","bounced","hit") and H[k]["press"] in ("digital","zps","adt")]
JS="""(async()=>{ const c=CC,A=KIN[c],S=(window.SS||(window.SS={}))[c]||(SS[c]=await SW.load(c)); S.place(0); const o=[]; for(const [i,q] of RR){ const t=q.press==='adt'?'adt'+q.v:q.press,row=[i],lv=!q.f; let X,y,P; const e=SW.press(S,t,Math.max(1,q.hp),q.f?q.dmg||3:undefined);
  if(lv){ const v=q.fox?7:5; let at=17; while(at<21&&!q.path[at]) at++; if(at>=21){ o.push([i,[0,99],[0,99],[0,99]]); continue } const s=q.path[at],age=s[4],k=age-(at-17); X=s[0][0][0]*q.D+SW.LASER.off[0]*Math.min(3,age*v/11.25)-v*(at-17); y=s[0][0][1]; P=(q.fox?MATCH.FOXB:SW.beam)(k<9?k:undefined) }
  for(let w=0;w<3;w++){ let z,F; try{ if(!w){ z=SIT.state(S,q); F=SW.frames(S,z.T,z.key,z.o) } else { z=REAL.make(S,q,w===2?A:null); F=z.F } }catch(x){ row.push(null); continue } let got=[],at=0;
    if(lv){ const L=SW.before(S,z.T,z.key,y,P.r,P,false),U=F.map(g=>SW.body(g.H,y,P.r,P.v)); SW.reflect(L,F,U,e,y,P,got); at=w?X:q.X+z.T[z.key-1].x+F.x0 } else { const g=ARC.presses(S,z,q.f,16,[e],F,16,z.T[z.key-1].x+F.x0,60,new Map()); got=g?g[0]:[] }
    let yes=0,edge=99; for(let k=0;k<got.length;k+=2){ if(at>=got[k]&&at<=got[k+1]) yes=1; edge=Math.min(edge,Math.abs(at-got[k]),Math.abs(at-got[k+1])) } row.push([yes,+edge.toFixed(3)]) } o.push(row) } return JSON.stringify(o) })()"""
if sys.argv[1]!="sum":
    by={}; T=time.time(); out=[]
    for i,(k,h,r) in enumerate(load()):
        if i%parts!=part: continue
        q={x:r[x] for x in ("s","id","fr","face","w","sx","sy","psx","dn","from","X") if x in r}; q.update(press=h["press"],v=h["v"],hp=h["hp"][0],rows=h["rows"],stop=h["j"],D=int(r["face"]*h["rows"][69][6]),y=r.get("y"))
        q.update(dict(f=r["f"],dmg=r["dmg"]) if "f" in r else dict(path=h["path"],fox=h["kind"]==54)); q["who"]=k[2]; by.setdefault(k[2],[]).append((i,q))
    try:
        w=start(); w.s.settimeout(200); w.js("window.KIN="+open("kin.json").read()+";1")
        for c,L in by.items():
            for k in range(0,len(L),200): out+=json.loads(w.js(JS.replace("CC",json.dumps(c)).replace("RR",json.dumps(L[k:k+200]))))
    finally: end()
    json.dump(out,open(f"rc_{part}.json","w")); print(part,len(out),round(time.time()-T))
else:
    import pandas as pd; D=load(); o=[]
    for p in range(3):
        for i,*v in json.load(open(f"rc_{p}.json")):
            k,h,r=D[i]; o.append(dict(file=k[0],n=k[1],who=k[2],games="own" if h["src"]=="own" else "others",projectile={54:"Fox laser",55:"Falco laser"}.get(h["kind"],"other") if "f" not in r else "other",state=r["s"],press=h["press"],real=int(h["type"]=="reflected"),exact=int(h["ex"][0]=="reflected"),**{n:(x[0] if x else -1) for n,x in zip(("old","new","other"),v)},edge=v[1] and v[1][1]))
    d=pd.DataFrame(o); d.to_pickle("realcheck.pkl"); W=("exact","old","new","other"); f=lambda g:pd.Series({"presses":len(g),**{w:round(100*(g[w]==g.real).mean(),2) for w in W},**{w+" wrong":int((g[w]!=g.real).sum()) for w in W}})
    pd.set_option("display.width",220); print(d.groupby(["projectile","games"])[list(W)+["real"]].apply(f).to_string()); print(d.groupby("games")[list(W)+["real"]].apply(f).to_string()); print(d[(d.new!=d.real)|(d.other!=d.real)].to_string())

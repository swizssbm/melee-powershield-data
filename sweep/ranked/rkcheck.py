# the fast simulator against what really happened in the ranked games, for every simulated moment, like realcheck.py: "new" = the recorded frames played by the same character, "other" = handed over as if to another character, which is what the page's numbers use.
# usage: rkcheck.py <port> <part> 3 low for parts 0 to 2, then rkcheck.py sum. FROM=<k> starts at that set of rkq, for games that were added later
import sys,json,glob
if sys.argv[1]!="sum":
    import cdplib; from cdplib import *; part,parts=int(sys.argv[2]),int(sys.argv[3]); cdplib.PAGE="file:///"+os.getcwd().replace("\\","/")+"/page.html"
JS="""(async()=>{ const c=CC,A=KIN[c],S=(window.SS||(window.SS={}))[c]||(SS[c]=await SW.load(c)); S.place(0); const o=[]; for(const [i,q] of RR){ const t=q.press==='adt'?'adt'+q.v:q.press,row=[i],lv=!q.f; let X,y,P; const e=SW.press(S,t,Math.max(1,q.hp),q.f?q.dmg||3:undefined);
  if(lv){ const v=q.fox?7:5; let at=0; while(at<4&&!q.pt[at]) at++; if(at>=4){ o.push([i,[0,99],[0,99]]); continue } const s=q.pt[at],age=s[1],k=age-at; X=s[0][0]*q.D+SW.LASER.off[0]*Math.min(3,age*v/11.25)-v*at; y=s[0][1]; P=(q.fox?MATCH.FOXB:SW.beam)(k<9?k:undefined) }
  for(let w=1;w<3;w++){ let z,F; try{ z=REAL.make(S,q,w===2?A:null); F=z.F }catch(x){ row.push(null); continue } let got=[],at=0;
    if(lv){ const L=SW.before(S,z.T,z.key,y,P.r,P,false),U=F.map(g=>SW.body(g.H,y,P.r,P.v)); SW.reflect(L,F,U,e,y,P,got); at=X } else { const g=ARC.presses(S,z,q.f,16,[e],F,16,z.T[z.key-1].x+F.x0,60,new Map()); got=g?g[0]:[] }
    let yes=0,edge=99; for(let k=0;k<got.length;k+=2){ if(at>=got[k]&&at<=got[k+1]) yes=1; edge=Math.min(edge,Math.abs(at-got[k]),Math.abs(at-got[k+1])) } row.push([yes,+edge.toFixed(3)]) } o.push(row) } return JSON.stringify(o) })()"""
if sys.argv[1]!="sum":
    T=time.time(); out=[]; AT=json.load(open("rkq_from.json")); K=len(AT)
    try:
        w=start(); w.s.settimeout(200); w.js("window.KIN="+open("kin.json").read()+";1")
        for k in [k for k in range(int(os.environ.get('FROM','0')),K)][part::parts]:
            Q=json.load(open(f"rkq/{k}.json")); by={}
            for i,q in enumerate(Q):
                if q["press"] in ("digital","zps","adt"): by.setdefault(q["who"],[]).append((AT[k]+i,q))
            for c,L in by.items():
                for a in range(0,len(L),200): out+=json.loads(w.js(JS.replace("CC",json.dumps(c)).replace("RR",json.dumps(L[a:a+200]))))
            print(part,k,K,len(out),round(time.time()-T),flush=True)
    finally: end()
    json.dump(out,open(f"rkc_{os.environ.get('FROM','0')}_{part}.json","w"))
else:
    import pandas as pd; m=pd.read_pickle("moments.pkl"); o=[r for p in sorted(glob.glob("rkc_*_[012].json")) for r in json.load(open(p))]; assert len({r[0] for r in o})==len(o); d=m.iloc[[r[0] for r in o]].drop(columns="ex").copy(); d["new"]=[r[1][0] if r[1] else -1 for r in o]; d["other"]=[r[2][0] if r[2] else -1 for r in o]; d["edge"]=[r[1][1] if r[1] else 99 for r in o]; d["yes"]=(d.real=="reflected").astype(int); d["ex"]=(d.exact=="reflected").astype(int); d["g"]=d.set_
    f=lambda g:pd.Series({"presses":len(g),**{n:round(100*(g[c]==g.yes).mean(),2) for n,c in (("exact","ex"),("new","new"),("other","other"))},**{n+" wrong":int((g[c]!=g.yes).sum()) for n,c in (("exact","ex"),("new","new"),("other","other"))},"wrong with something else going on":int(((g.new!=g.yes)&(g.mixed==1)).sum())})
    pd.set_option("display.width",220); print(d.groupby("g").apply(f,include_groups=False).to_string()); print("all",f(d).to_dict()); print(d.groupby("kind").apply(f,include_groups=False).to_string()); d.to_pickle("rkcheck.pkl")
    b=d[d.new!=d.yes]; print(b[["file","n","who","kind","s","fr","press","v","hp","real","j","exact","new","other","edge","mixed"]].head(40).to_string())

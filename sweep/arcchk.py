# real presses against everything except Falco lasers: does the arc version give the real outcome?
import cdplib; from cdplib import *; import collections
cdplib.PAGE="file:///"+SP.replace("\\","/")+"/sweep/page.html"
A=json.load(open("attrs.json")); CH={0:"mario",1:"fox",2:"captain_falcon",3:"donkey_kong",4:"kirby",5:"bowser",6:"link",7:"sheik",8:"ness",9:"peach",10:"ice_climbers",12:"pikachu",13:"samus",15:"jigglypuff",16:"mewtwo",17:"luigi",18:"marth",19:"zelda",20:"young_link",21:"dr_mario",22:"falco",23:"pichu",24:"mr_game_and_watch",25:"ganondorf",26:"roy"}
src=sys.argv[2] if __name__=="__main__" else "zip"; D=json.load(open(f"fly_{src}_0.json"))
JS="""(async()=>{ const c=CC,R=RR,S=await SW.load(c); S.place(0); const o=[]; for(const [i,q] of R){ const z=SIT.state(S,q),F=SW.frames(S,z.T,z.key,z.o),t=q.press==='digital'?'digital':q.press==='zps'?'zps':'adt'+q.v,e=SW.press(S,t,Math.max(1,q.hp),q.dmg||3),ref=z.T[z.key-1].x+F.x0; const g=ARC.presses(S,z,q.f,16,[e],F,16,ref,60,new Map()); let yes=0,edge=99; if(g){ const a=g[0]; for(let k=0;k<a.length;k+=2){ if(a[k]<=0&&a[k+1]>=0) yes=1; edge=Math.min(edge,Math.abs(a[k]),Math.abs(a[k+1])) } } o.push([i,yes,+edge.toFixed(3),g?1:0]) } return JSON.stringify(o) })()"""
def norm(i,r):
    if r["press"] not in ("digital","zps","adt") or r["bad"] or r["type"] not in ("reflected","blocked","bounced","hit") or r["lag"]>1 or r["kind"]==54: return
    if r["s"] not in (14,15,16,17,18,20,21,39,40,41,42,43) and not 70<=r["s"]<=74: return
    P=r["path"]; k=16; 
    if not P[k] and not P[k+1] and not P[k+2]: return
    q=[p for p in P[12:20] if p]; dx=q[-1][0]-q[0][0]; s=1 if dx>0 else -1
    if abs(dx)<.5: return
    who=CH.get(r["ch"]); 
    if not who: return
    a=A[who]; f=[[s*p[0],p[1],p[2],p[3],p[4]] if p else None for p in P]
    top=a["walk"][2] if r["s"] in (14,15,16,17,42,43) or r["s"]>=70 else a["dash"][3]
    gv=s*r["gv"]; return who,dict(s=r["s"],id=r["id"],fr=r["fr"],face=int(s*r["face"]),w=gv/top,sx=s*r["sx"],sy=r["sy"],psx=s*r["psx"],dn=r["dn"],hp=r["hp"],press=r["press"],v=r["v"],dmg=r["dmg"],f=f)
if __name__=="__main__":
    by=collections.defaultdict(list)
    for i,r in enumerate(D):
        z=norm(i,r)
        if z: by[z[0]].append((i,z[1]))
    out=[]; T=time.time()
    try:
        w=start(); w.s.settimeout(100)
        for c,L in by.items(): out+=json.loads(w.js(JS.replace("CC",json.dumps(c)).replace("RR",json.dumps(L))))
    finally: end()
    json.dump(out,open(f"arcout_{src}.json","w")); import pandas as pd
    d=pd.DataFrame([dict(i=i,yes=y,edge=e,alive=a,kind=D[i]["kind"],s=D[i]["s"],press=D[i]["press"],type=D[i]["type"],real=int(D[i]["type"]=="reflected"),ch=D[i]["ch"],age=D[i]["age"]) for i,y,e,a in out]); d["ok"]=d.yes==d.real; d.to_pickle(f"arc_{src}.pkl")
    print(len(d),round(d.ok.mean()*100,2),round(time.time()-T)); print(d.groupby("kind").ok.agg(["size","mean"]).round(3).T.to_string()); print(d.groupby("s").ok.agg(["size","mean"]).round(3).T.to_string()); print(pd.crosstab(d.real,d.yes)); print(d[~d.ok].head(25).to_string())

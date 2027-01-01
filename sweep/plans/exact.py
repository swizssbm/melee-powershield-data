# the new code against the exact simulator: same character, same laser, same press frame -> same outcome? usage: exact.py <port> <characters> low
import sys,time,json,os,collections; import cdplib; from cdplib import *
cdplib.PAGE="file:///"+os.getcwd().replace("\\","/")+"/page.html"
JS="""(async()=>{ const Q=PLANS,S=(window.SX||(window.SX={}))[%s]||(SX[%s]=await SW.load(%s)),c=%s; S.place(0); const X1=-45.359,sp=170,o=[0,0,0,0],ty={reflected:0,none:1,gone:2,blocked:3,bounced:3,hit:4},R={},odd=[]; const note=(p,t,a,b,w)=>{ const k=p+'|'+t; (R[k]=R[k]||[0,0])[a===b?0:1]++; if(a!==b) odd.push([p,t,a,b,...w]) };
 const TECH=Q.TECH,arr=(T,lo,hi)=>{ const A=[]; for(let n=lo;n<=hi;n++) if(T[n]) A.push({...T[n]}); return A };
 for(const post of ['stand','crouch']){ const T=S.timeline(post),ks=Object.keys(T).map(Number).sort((a,b)=>a-b),lo=Math.max(ks[0],sp-60),hi=Math.min(ks[ks.length-1],sp+70),A=arr(T,lo,hi),x=A[0].x; for(const P of [185,187,188,189,190,191,192,193]){ const E={T:A,key:P-lo,o:{sx:0,sy:post==='crouch'?-1:0}}; for(let a=0;a<49;a+=%d){ const k=P-sp+1; Q.press(S,E,a,X1+5*(k-1),k,60,o); TECH.forEach((t,i)=>{ const r=S.run(post,{y:Q.TI[a].y,spawn:sp},t,P,{runner:false}); note(post,t,o[i],ty[r.type]??r.type,[a,P]) }) } const k=P-sp+1; } for(let a=0;a<49;a++){ const r=S.run(post,{y:Q.TI[a].y,spawn:sp},null,null,{runner:false}); note(post,'bare',Q.bare(S,{T:A,key:0},a,X1+5*(lo-sp),lo-sp+1,0,120),ty[r.type]??r.type,[a]) } }
 for(const [post,dir] of [['dash_forward',-1],['dash_back',1]]){ const D=Q.dashes(S,dir),x0=dir>0?S.M.x_back:S.M.x; for(const P of dir<0?[185,186,187,188]:[188,190,191,193]) for(const d of (dir<0?[5,6,8,10,13]:[2,3,5,8,11])){ const d0=P-d+1,E=D.L[d]; if(!E) continue; for(let a=0;a<49;a+=%d){ const k=P-sp+1; Q.press(S,E,a,X1-x0+5*(k-1),k,60,o); TECH.forEach((t,i)=>{ let r; try{ r=S.run(post,{y:Q.TI[a].y,spawn:sp,d0},t,P,{runner:false}) }catch(e){ r={type:'err '+e.message} } note(post,t,o[i],ty[r.type]??r.type,[a,d0,d]) }) } } }
 return JSON.stringify({R,odd:odd.slice(0,4000),x:[S.M.x,S.M.x_back]}) })()"""
W=None; tot=collections.Counter(); O=[]
try:
    W=start(); W.s.settimeout(110)
    for c in sys.argv[2].split(","):
        j=json.dumps(c); t=time.time(); r=json.loads(W.js(JS%(j,j,j,j,3,3))); g=collections.Counter()
        for k,(a,b) in r["R"].items(): p=k.split("|")[0]; g[p,"same"]+=a; g[p,"other"]+=b
        for k,v in g.items(): tot[k]+=v
        O+=[[c]+o for o in r["odd"]]; print(c,r["x"],{p:(g[p,"same"],g[p,"other"]) for p in ("stand","crouch","dash_forward","dash_back")},round(time.time()-t,1),"s",flush=True)
finally: end()
print(dict(tot)); print(collections.Counter((o[1],o[2],str(o[3]),str(o[4])) for o in O).most_common(25)); json.dump(O,open("odd_%s.json"%sys.argv[1],"w"))

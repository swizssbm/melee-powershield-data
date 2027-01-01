# plans.js against the exact simulator with Falco firing from close by (forward jumps) and from far away: the same laser and the same press frame. usage: near.py <port> <characters> low
import sys,time,json,os,collections; import cdplib; from cdplib import *
cdplib.PAGE="file:///"+os.getcwd().replace("\\","/")+"/page.html"
JS="""(async()=>{ const Q=PLANS,S=(window.SX||(window.SX={}))[%s]||(SX[%s]=await SW.load(%s)); const o=[0,0,0,0],ty={reflected:0,none:1,gone:2,blocked:3,bounced:3,hit:4},R={},odd=[]; const note=(p,t,a,b,w)=>{ const k=p+'|'+t; (R[k]=R[k]||[0,0])[a===b?0:1]++; if(a!==b) odd.push([p,t,a,b,...w]) }; const sp=170,X1=-45.35896;
 for(const gap of [22,27.3,33,80]){ for(const post of ['stand','crouch','dash_forward','dash_back']){ const M0=S.M0,base=post==='dash_back'?M0.x_back:M0.x,dx=gap-Q0+X1-base; S.place(dx); const x0=post==='dash_back'?S.M.x_back:S.M.x,dash=post.startsWith('dash'),dir=post==='dash_back'?1:-1; const first=Math.round((gap-Q0)/5)+sp;
   if(dash){ const D=Q.dashes(S,dir); for(const P of [first-4,first-2,first]) for(const d of dir<0?[5,7]:[2,4,7]){ const E=D.L[d],d0=P-d+1; for(let a=0;a<49;a+=4){ const k=P-sp+1; Q.press(S,E,a,X1-x0+5*(k-1),k,60,o); Q.TECH.forEach((t,i)=>{ let r; try{ r=S.run(post,{y:Q.TI[a].y,spawn:sp,d0},t,P,{runner:false,nana:false}) }catch(e){ r={type:'err '+e.message} } note(post,t,o[i],ty[r.type]??r.type,[gap,a,P,d]) }) } } }
   else { const T=S.timeline(post),ks=Object.keys(T).map(Number).sort((a,b)=>a-b),lo=Math.max(ks[0],sp-60),hi=Math.min(ks[ks.length-1],sp+70),A=[]; for(let n=lo;n<=hi;n++) if(T[n]) A.push({...T[n]}); for(let P=first-4;P<=first+1;P++){ const E={T:A,key:P-lo,o:{sx:0,sy:post==='crouch'?-1:0}}; for(let a=0;a<49;a+=3){ const k=P-sp+1; Q.press(S,E,a,X1+5*(k-1),k,60,o); Q.TECH.forEach((t,i)=>{ const r=S.run(post,{y:Q.TI[a].y,spawn:sp},t,P,{runner:false,nana:false}); note(post,t,o[i],ty[r.type]??r.type,[gap,a,P]) }) } } } } }
 S.place(0); return JSON.stringify({R,odd:odd.slice(0,3000)}) })()""".replace("Q0","14.6402")
tot=collections.Counter(); O=[]
try:
    W=start(); W.s.settimeout(110)
    for c in sys.argv[2].split(","):
        j=json.dumps(c); t=time.time(); r=json.loads(W.js(JS%(j,j,j))); g=collections.Counter()
        for k,(a,b) in r["R"].items(): p=k.split("|")[0]; g[p,"same"]+=a; g[p,"other"]+=b; tot["same"]+=a; tot["other"]+=b
        O+=[[c]+o for o in r["odd"]]; print(c,{p:(g[p,"same"],g[p,"other"]) for p in ("stand","crouch","dash_forward","dash_back")},round(time.time()-t,1),"s",flush=True)
finally: end()
print(dict(tot)); print("about reflecting",sum(0 in (o[3],o[4]) for o in O)); print(collections.Counter((o[1],str(o[3]),str(o[4]),o[5]) for o in O).most_common(14)); print(O[:6]); print([o for o in O if 0 in (o[3],o[4])][:8])

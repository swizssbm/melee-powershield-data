# the finished dash plans in out/<character>_<jump>.json played again in the exact simulator: every timing from every one of the five spots. usage: full.py <port> <characters> <jumps, e.g. 01234> low
import sys,time,json,os,collections; import cdplib; from cdplib import *
cdplib.PAGE="file:///"+os.getcwd().replace("\\","/")+"/page.html"
JS="""(async(c,j,L)=>{ const Q=PLANS,S=(window.SX||(window.SX={}))[c]||(SX[c]=await SW.load(c)),M0=S.M0,sp=170,ty={reflected:0,none:1,gone:1,blocked:2,bounced:2,hit:3},ALL=[30,40,50,60,70,80,90]; const R=[];
 const jobs=[]; for(const p of L){ const r={A:[0,1,2,3].map(()=>new Array(49).fill(0)),bad:{}}; R.push(r); for(let a=0;a<49;a++){ const m=Q.SHIFT[j][a]; if(m===m) for(const s of [-2,-1,0,1,2]) jobs.push([ALL[p.sp]+s-m-14.6402-45.35896-(p.kind===3?M0.x_back:M0.x),p,a,r]) } }
 jobs.sort((x,y)=>x[0]-y[0]||x[1].kind-y[1].kind); // the same spot only once: moving the defender is the slow part
 for(const [dx,p,a,q] of jobs){ S.place(dx); const P=sp+p.F-Q.TI[a].b-17; let r; try{ r=S.run(p.kind===2?'dash_forward':'dash_back',{y:Q.TI[a].y,spawn:sp,d0:P-p.F+p.D},Q.TECH[p.t],P,{runner:false,nana:false}) }catch(e){ r={type:e.message} } const z=ty[r.type]; if(z===undefined) q.bad[r.type]=(q.bad[r.type]||0)+1; else q.A[z][a]+=20 }
 S.place(0); return JSON.stringify(R) })(%s,%d,%s)"""
n=collections.Counter(); odd=[]; B=collections.Counter()
try:
    W=start(); W.s.settimeout(110)
    for c in sys.argv[2].split(","):
        for j in map(int,sys.argv[3]):
            if not os.path.exists(f"out/{c}_{j}.json"): print("no",c,j); continue
            L=[p for p in json.load(open(f"out/{c}_{j}.json"))["out"] if p["kind"]>1 and p["g"]==1 and p["sp"] in (3,5) and p["late"]==(p["sp"]==5)]; t=time.time(); R=json.loads(W.js(JS%(json.dumps(c),j,json.dumps([{k:p[k] for k in ("kind","sp","t","D","F")} for p in L]))))
            for p,r in zip(L,R):
                B.update(r["bad"])
                for a in range(49):
                    x=[p["A"][z][a] for z in range(4)]; y=[r["A"][z][a] for z in range(4)]; n["all"]+=1; n["same"]+=x==y; n["reflected the same"]+=x[0]==y[0]
                    if x[0]!=y[0]: odd.append((c,j,p["kind"],p["sp"],p["t"],p["D"],p["F"],a,x,y))
            print(c,j,len(L),round(time.time()-t,1),"s",flush=True)
finally: end()
print(dict(n),dict(B)); print(odd[:8])

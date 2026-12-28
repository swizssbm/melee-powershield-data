# the scans of rkall.py as the tables the likelihood and the simulation read. usage: RKOUT=rows/<name>_<part> rkrows.py <name>:<part>, several at once, then rkmerge.py
# -> pr_rk_9.json, tx_9.json, ts_9.json, zz_zip_9.json, btns_9.pkl (presses), moments.pkl (one row per simulated moment, like all2.pkl) and rkq/<k>.json (the recorded frames of 8,000 moments each, in the same order)
import sys; names=sys.argv[1:]; sys.argv=["x","11598"]
import json,os,pickle,re,time,numpy as np,pandas as pd,arcchk,glob
from scanio import batches
from sit import C as COLS,SL
from sitjson import rows
T=time.time(); S=os.environ.get("RK_LISTS","../rk")+"/"; HD={}
for g in ("rest","falco","dr","df","pf","pr","xr","xf","yr","yf","zr","zf"):
    if os.path.exists(S+f"heads_{g}.json"): HD.update(json.load(open(S+f"heads_{g}.json")))
O=os.environ.get("RKOUT","."); os.makedirs(O+"/rkq",exist_ok=True); [os.remove(f) for f in glob.glob(O+"/rkq/*.json")]
LO,HI=-1.5,16; pr=[];tx=[];ts=[];zz=[];bt={}; games=0; mod=0; M=[]; Q=[]; nq=0; no=dict(hist=0,when=0,shape=0); allm=0; OKS=(14,15,16,17,18,20,21,39,40,41,42,43); sim=[]; seen=set()
def flush():
    global Q,nq
    if Q: json.dump(Q,open(f"{O}/rkq/{nq}.json","w")); nq+=1; Q=[]
for nm in names:
    for _,_,r in batches(*nm.split(':')):
        games+=r["games"]; mod+=len(r["mod"]); k2={tuple(x[:3]) for x in r["tx"]}
        for x in r["pr"]:
            t=x[24] if x[24] is not None else x[12]
            if x[6]==1 and (LO<=t<HI or x[24] is None and (x[0],x[1],x[2]) in k2) or x[6]==0 and x[26] is None and x[13]=="hit" and abs(x[12])<=1: pr.append(x)
        tx+=r["tx"]; ts+=r["ts"]; zz+=[x[:7]+[x[10]] for x in r["z"]]; sim+=r["z"]
        for f,i,n,o in r["bt"]: bt[(f,i,n)]=[tuple(x) if x else None for x in o]
        H={(h["f"],h["n"],h["ch"]):h for h in r["h"]}; W={(w[0],w[1],w[2]):w for w in r["w"]}
        d=pd.DataFrame([["rk"]+x for x in r["ga"]],columns=["src"]+COLS); L=[]; allm+=len(d)
        if len(d):
            d=d[d.char<27]; d["who"]=d.char.map(lambda k:SL[k]); d["dir"]=d.vx.map(lambda v:1 if v>0 else -1 if v<0 else 0); port={(a,b,w):c for a,b,c,w in zip(d.file,d.n,d.i,d.who)}
            for k,v in ((55,5),(54,7)):
                for q in rows(d[d.kind==k]):
                    if abs(q["cvy"])<1e-3 and abs(q["cv"]-v)<.01 and q["lag"]<=1 and (q["s"] in OKS or 70<=q["s"]<=74) and q["type"] in ("reflected","blocked","bounced","hit"):
                        q["from"]=q["X"]-v*(q["k"]-1); L.append(("falco" if k==55 else "fox",k,None,port[(q["file"],q["n"],q["who"])],"falco" if k==55 else "fox",q["press"],q))
        for i,x in enumerate(r["fly"]):
            if x["kind"]==54: continue
            q=dict(x); q["press"]=q["press"] if q["press"] in ("digital","zps","adt") else "digital"; z=arcchk.norm(i,q)
            if z: L.append(("other",x["kind"],x["ist"],x["i"],SL[x["ok"]] if 0<=x["ok"]<27 else None,x["press"],dict(z[1],who=z[0],file=x["f"],n=x["n"])))
        for st,k,ist,i,own,press,q in L:
            ch=SL.index(q["who"]); h=H.get((q["file"],q["n"],ch)); w=W.get((q["file"],q["n"],ch)); key=(q["file"],q["n"],i)
            if key in seen: continue
            if not h: no["hist"]+=1; continue
            if not w: no["when"]+=1; continue
            seen.add(key); hd=HD[q["file"]] if q["file"] in HD else dict(ports=[0,1,2,3],names=["x"]*4); a=hd["ports"].index(i); rk=[x.split()[0] if x else "" for x in hd["names"]][:2] if q["file"] in HD else ["",""]; a=a if q["file"] in HD else 0
            j=dict(rows=[x and x[:13] for x in h["rows"]],stop=h["j"],D=int(q["face"]*h["rows"][69][6]),hp=round(h["hp"][0],2),who=q["who"]); j.update(dict(f=q["f"],dmg=q["dmg"]) if st=="other" else dict(y=q["y"],fox=st=="fox",**{"from":q["from"]})); j.update(press=h["press"],v=h["v"]); j.update({} if st=="other" else dict(pt=[p and [p[0][0],p[4]] for p in h["path"][17:21]])); Q.append(j)
            M.append(dict(set_=st,kind=k,ist=ist,src="rk",file=q["file"],n=q["n"],i=i,who=q["who"],own=own,s=q["s"],fr=q["fr"],face=q["face"],w=q["w"],sx=q["sx"],hp=q["hp"],press=press,v=q["v"],y=q["y"] if st!="other" else (q["f"][16] or q["f"][17] or q["f"][18])[1],rank=rk[a],arank=rk[1-a],pair=q["file"].rsplit("-",1)[0],real=h["type"],j=h["j"],mixed=int(h["ex"][3]) if len(h["ex"])>3 else 0,exact=h["ex"][0],ex=w[6:]))
            if len(Q)==8000: flush()
flush()
json.dump([games,pr],open(O+"/pr_rk_9.json","w")); json.dump(tx,open(O+"/tx_9.json","w")); json.dump(ts,open(O+"/ts_9.json","w")); json.dump([games,zz],open(O+"/zz_zip_9.json","w")); pickle.dump(bt,open(O+"/btns_9.pkl","wb")); m=pd.DataFrame(M); m.to_pickle(O+"/moments.pkl"); json.dump(sim,open(O+"/rkz_9.json","w"))
print(names,"games",games,"modded",mod,"presses kept",len(pr),"attempts listed",allm,"moments",len(m),"left out",no,"parts",nq,round(time.time()-T),"s"); print(m.groupby("kind").size().sort_values(ascending=False).to_dict()); print(m["rank"].value_counts().to_dict())

# the page's numbers against the saved results, worked out separately. arguments: port, falco | fox | rest
import cdplib,random; from cdplib import *; import numpy as np
M=os.path.join(HOME,r"."); cdplib.PAGE="file:///"+(M+"\\window-explorer\\index.html").replace("\\","/").replace(" ","%20"); what=sys.argv[2]; S=M+"\\data\\sweep\\"; random.seed(len(what)*7); F4=["digital","zps","adt49","adt94"]; H12=list(range(60,0,-5)); G=dict(both=[0,1],hit=[0],near=[1])
w=start()
try:
    for _ in range(60):
        if w.js("!!(window.EX&&EX.mean)||document.getElementById('ratio').textContent==='!'"): break
        time.sleep(.25)
    w.js("LAND0=LAND=100;1") # the slider starts at 95: compare the raw results
    print("page says",w.js("document.getElementById('ratio').textContent+' | '+document.getElementById('other').textContent+' | '+document.getElementById('say').textContent+' | '+document.getElementById('based').textContent"))
    seen=w.js("EX.D.seen"); hk=w.js("EX.D.hk"); bad=[]; n=0
    def interp(v,lo,hi): return np.mean([np.interp(h,H12[::-1],v[::-1]) for h in range(lo,hi+1)])
    def ref(k,cs,ps,lo,hi,g):
        o=[]
        for t in range(4):
            l=[]
            for c in cs:
                for p in ps:
                    a,f=get(k,c,p); a=a[G[g]].sum(); 
                    if a<=THR(k): continue
                    v=f[G[g]].sum(0)[t]/a; l.append(v[lo-1:hi].mean() if k<2 else interp(v,lo,hi))
            o.append(float(np.mean(l)) if l else None)
        return o
    if what=="falco": z=np.load(S+"near_falco_real_heights.npz"); wy=[str(x) for x in z["ways"]]; ix=np.array([[wy.index(f"{t}|{h}") for h in range(1,61)] for t in F4]); Q=z["frames"][:,:,:,ix.ravel()].astype("f8").reshape(25,8,47,4,60,3); A=z["shares"].astype("f8"); get=lambda k,c,p:(A[c,p,:,:2].sum(0),Q[c,p].sum(0)[...,:2].transpose(2,0,1)); THR=lambda k:.02; ks=[0]
    if what=="fox": z=np.load(S+"near_lasers_by_height.npz"); A=z["fox_shares"].astype("f8"); Q=z["fox_frames"].astype("f8"); a,b=int(seen[1][0]*10),int(seen[1][1]*10)+1; get=lambda k,c,p:(A[c,p,a:b,:2].sum(0),Q[c,p,a:b].sum(0)[...,:2].transpose(2,0,1)); THR=lambda k:.02; ks=[1]
    if what=="rest":
        z=np.load(S+"near_projectiles.npz"); B=z["by_health"].astype("f8"); KN={49:"Dr. Mario's pill",95.0:"Samus's homing missile",95.1:"Samus's super missile",94:"Samus's Charge Shot",99:"Peach's turnip",58:"Link's bomb",59:"Young Link's bomb",60:"Link's boomerang",61:"Young Link's boomerang",106:"Ice Climbers' ice block",86:"Yoshi's egg",48:"Mario's fireball",105:"Luigi's fireball",89:"Pikachu's Thunder Jolt"}; kk=[KN[round(float(x),1)] for x in z["kinds"]]; ks=list(range(2,16))
        def get(k,c,p): a,b=int(seen[k][0]*2),int(np.ceil(seen[k][1]*2-1e-6)); q=B[kk.index(hk[k]),c,p,:2,a:b].sum(1); return q[:,0],q[:,1:].reshape(2,4,12)
        MX={k:max(get(k,c,p)[0].max() for c in range(25) for p in range(8)) for k in ks}; THR=lambda k:MX[k]*25/60000
    al=(list(range(25)),list(range(8))); T=[(k,*al,60,60,g) for k in ks for g in G]+[(k,*al,45,60,"both") for k in ks]+[(random.choice(ks),random.choice([al[0],[random.randrange(25)]]),random.choice([al[1],[random.randrange(8)]]),*sorted([random.choice(H12),random.choice(H12)]),random.choice(list(G))) for _ in range(40)]; worst=0
    for q in T:
        r=ref(*q); v=w.js(f"EX.mean({q[0]},{q[1]},{q[2]},{q[3]},{q[4]},'{q[5]}').map(x=>Number.isFinite(x)?x:null)"); n+=1; d=max(abs((x or 0)-(y or 0)) for x,y in zip(r,v)); worst=max(worst,d)
        if d>.004 or [x is None for x in r]!=[x is None for x in v]: bad.append((q,r,v))
        if q[1]==al[0] and q[2]==al[1] and q[3:] in((60,60,"both"),(60,60,"hit"),(45,60,"both")) and q in T[:4*len(ks)]: print(f"{hk[q[0]]:26s}{q[3]}-{q[4]} {q[5]:5s}",np.round(r,2),f"{r[1]/r[0]:.1f}x +{r[1]-r[0]:.2f}")
    print(what,n,"compared, largest difference",round(worst,4),"not matching",len(bad),bad[:2])
    if what=="falco":
        ad=z["frames"]; wv=[(random.randrange(25),random.randrange(8),random.randrange(98),random.randrange(4)) for _ in range(12)]; d=[]
        for c,p,v,h in wv: f=ad[c,p,:,wy.index(f"adt{43+v}|{[60,45,30,15][h]}")].astype("f8"); d.append(abs(f[...,:2].sum()/A[c,p,:,:2].sum()-w.js(f"EX.adt({c},{p},{v},{h},'both')")))
        print("ADT chart, largest difference",round(max(d),4)); m=np.load(S+"near_falco_more_stances.npz"); d=[]
        for _ in range(12): c,j,t=random.randrange(25),random.randrange(30),random.randrange(4); f=m["frames"][c,j,:,t,2,:2].astype("f8").sum()/m["shares"][c,j,:,:2].astype("f8").sum(); d.append(abs(f-w.js(f"EX.finer({c},{j},{t},EX.weigh(50,50),'both')")))
        print("finer stances, largest difference",round(max(d),4))
        import pandas as pd; H=pd.read_csv(S+"falco_height_totals.csv"); X=H[["overhead","hits","dps_can","dps_cannot","hits_too_high","hits_too_low"]].to_numpy().reshape(25,8,6); Y=np.array(w.js("Array.from({length:25},(_,c)=>Array.from({length:8},(_,p)=>EX.tot(c,p)))")); print("breakdown counts that differ from the saved table",int((X!=Y).sum()),"of",X.size)
        print("colours of a height always add up to 1:",w.js("Array.from({length:25*8*47},(_,i)=>EX.mixOf(Math.floor(i/376),Math.floor(i/47)%8,i%47).reduce((a,b)=>a+b,0)).every(v=>Math.abs(v-1)<.011)")); b=pd.read_csv(S+"falco_height_breakdown.csv"); q=b[(b.hits=="never")].merge(b[b.hits!="never"].groupby(["character","stance"]).height.agg(["min","max"]).reset_index(),on=["character","stance"]); print("heights that never hit but are not above every one that does:",q[(q.height<q["max"])&~q.group.str.contains("shield")].groupby(["character","stance"]).size().to_dict())
finally: end()

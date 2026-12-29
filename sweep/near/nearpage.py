# data/sweep/near_*.npz -> window-explorer/sim-data.js and window-explorer/heights/<number>.js
import os; HOME=os.environ.get("PS_HOME",".")
# "types" (needs only data/sweep/near_falco_*.npz and near_lasers_by_height.npz) writes window-explorer/falco-types.js: Falco's lasers again, split into the five height types and by what each laser does to the character in that stance (see fit)
# parts: "falco", "fox", "rest" work out their pieces (run them side by side), then "join" writes the page files and data/sweep/simulation_windows.npz + simulation_summary.csv, which the charts use
import numpy as np, pandas as pd, json, sys, os, zlib, base64
D=HOME; S=D+"\\data\\sweep\\"; W=D+"\\window-explorer\\"; F4=["digital","zps","adt49","adt94"]; H12=list(range(60,0,-5))
KN={55:"Falco's laser",54:"Fox's laser",49:"Dr. Mario's pill",95.0:"Samus's homing missile",95.1:"Samus's super missile",94:"Samus's Charge Shot",99:"Peach's turnip",58:"Link's bomb",59:"Young Link's bomb",60:"Link's boomerang",61:"Young Link's boomerang",106:"Ice Climbers' ice block",86:"Yoshi's egg",48:"Mario's fireball",105:"Luigi's fireball",89:"Pikachu's Thunder Jolt"}; KS=list(KN)
FS=np.array([0,32.]); code=lambda a:np.where(np.isfinite(a),np.clip(np.round(254*np.sqrt(np.clip(np.nan_to_num(a),0,32)/32)),0,254),255).astype("u1")
pk=lambda a:base64.b64encode(zlib.compress(np.ascontiguousarray(a).tobytes(),9)).decode()
def pk2(a): # two-byte numbers: every value minus the one before it along the last axis, low bytes first, then high bytes (packs much smaller)
    a=np.ascontiguousarray(a).astype("<u2"); d=a.copy(); d[...,1:]=a[...,1:]-a[...,:-1]; b=d.reshape(-1).view("u1").reshape(-1,2); return base64.b64encode(zlib.compress(b.T.tobytes(),9)).decode()
def seen(k): # the heights 98% of the real ones came in at, when they reached the defender. Falco: his short hop lasers
    if k==55: return [4.4927,20.7527]
    c=pd.read_csv(S+"work\\contact_heights.csv"); h=c["at"][c.k==k]; return [max(0.,round(float(h.quantile(.01)),2)),min(30.,round(float(h.quantile(.99)),2))]
avg=lambda f,n:np.divide(f,n,out=np.zeros(f.shape),where=n>1e-6)
def fit(P,Y,e=.005): # what every laser does to a character in a stance, at full shield. P: ...,heights,20 shares. 0 hits and normal can, 1 hits too high, 2 hits too low, 3 hits in a gap, 4 overhead normal can, 5 overhead only ZPS can, 6 out of reach, 7 Link's shield. +16 = normal can reflect it somehow
    hit,hy=P[...,0],P[...,2]; can=P[...,3:7].sum(-1)>=e; zps=P[...,7:11].sum(-1); h=hit>=e; ch=P[...,3]>=e*np.maximum(hit,e); hi=np.where(can.any(-1),np.where(can,Y,-1e9).max(-1),np.inf)[...,None]; lo=np.where(can.any(-1),np.where(can,Y,1e9).min(-1),np.inf)[...,None]
    return (np.where(~h&(hy>=e),7,np.where(~h&can,4,np.where(~h&(zps>=e),5,np.where(~h,6,np.where(ch,0,np.where(np.isinf(hi)|(Y>hi),1,np.where(Y<lo,2,3)))))))+16*can).astype("u1")
part=sys.argv[1] if __name__=="__main__" else ""
if part=="falco":
    z=np.load(S+"near_falco_real_heights.npz"); P=z["shares"].astype(float); R=z["frames"][...,:2]; wy=[str(w) for w in z["ways"]]; n=P[...,:2].sum(2) # 25,8,2
    full=np.array([[wy.index(f"{t}|{h}") for h in range(1,61)] for t in F4]); f=R[:,:,:,full.ravel()].astype("f8").sum(2).reshape(25,8,4,60,2)
    ad=np.array([[wy.index(f"adt{v}|{h}") for h in (60,45,30,15)] for v in range(43,141)]); g=R[:,:,:,ad.ravel()].astype("f8").sum(2).reshape(25,8,98,4,2)
    m=np.load(S+"near_falco_more_stances.npz"); mn=m["shares"][...,:2].astype(float).sum(2); mf=m["frames"][...,:2].astype("f8").sum(2) # 25,30,4,12,2
    # the height breakdown
    e=.005; hit,near,hy=P[...,0],P[...,1],P[...,2]; dh=P[...,3]; dn=P[...,4]; dps=P[...,3:7].sum(-1); zh=P[...,7]; zps=P[...,7:11].sum(-1); H=pd.read_csv(S+"falco_height_breakdown.csv"); Y=H.drop_duplicates("laser_id").sort_values("laser_id").height.to_numpy()
    can=dps>=e; h=hit>=e; ch=dh>=e*np.maximum(hit,e); hi=np.where(can.any(-1),np.where(can,Y,-1e9).max(-1),np.inf)[...,None]; lo=np.where(can.any(-1),np.where(can,Y,1e9).min(-1),np.inf)[...,None]
    # 0 hits and DPS can, 1 hits too high, 2 hits too low, 3 hits in a gap, 4 overhead DPS can, 5 overhead only ZPS can, 6 out of reach, 7 Link's shield
    cat=np.where(~h&(hy>=e),7,np.where(~h&can,4,np.where(~h&(zps>=e),5,np.where(~h,6,np.where(ch,0,np.where(np.isinf(hi)|(Y>hi),1,np.where(Y<lo,2,3)))))))
    old=H.group.to_numpy().reshape(25,8,47); names=["hits, DPS can reflect","hits, too high for DPS","hits, too low for DPS","hits, in a gap for DPS","overhead, DPS can reflect","overhead, only ZPS can reflect","overhead, out of reach","stopped by Link's shield"]; assert (np.array(names,dtype=object)[cat]==old).all(); print("breakdown groups match the saved table")
    def lv(x,of): r=np.divide(x,of,out=np.zeros(x.shape),where=of>=e); c=np.clip(np.round(r*200),1,199); return np.where((of<e)|(r<e),0,np.where(r>=.995,200,c)).astype("u1")
    one=np.ones(hit.shape); bd=np.stack([lv(hit,one),lv(hy,one),lv(near,one),lv(dh,hit),lv(zh,hit),lv(dn,near)],0)
    np.savez("pg_falco.npz",n=n/47,f=avg(f,n[:,:,None,None]),adt=avg(g,n[:,:,None,None]),mn=mn/47,mf=avg(mf,mn[:,:,None,None]),cat=(cat+16*can).astype("u1"),bd=bd,Y=Y,out=1-P[...,:3].sum(-1).mean(-1),hy=hy.mean(-1))
def heights(n,f,nh,fh): # n: g,c,p,300 | f: t,g,c,p,300 at full shield | nh: g,c,p,60 | fh: t,12,g,c,p,60
    w=lambda a:np.round(255*np.sqrt(a/max(1e-9,a.max()))).astype("u1"); return dict(n=pk(w(n)),f=pk(code(avg(f,n))),nh=pk(w(nh)),fh=pk(code(avg(fh,nh))))
if part in("falco","fox"):
    z=np.load(S+"near_lasers_by_height.npz"); P=z[part+"_shares"].astype(float); V=z[part+"_frames"][...,:2]; ix=[h-1 for h in H12]; n=P[...,:2].transpose(3,0,1,2); v=V[:,:,:,:,ix].astype("f8") # 25,8,300,4,12,2
    q=v.reshape(25,8,60,5,4,12,2).sum(3); nh=n.reshape(2,25,8,60,5).sum(-1); np.savez(f"pc_{part}.npz",n=n.sum(1),f=v[:,:,:,:,0].transpose(3,4,0,1,2).sum(2)); json.dump(heights(n,v[:,:,:,:,0].transpose(3,4,0,1,2),nh,q.transpose(3,4,5,0,1,2)),open(f"ph_{part}.json","w"))
    if part=="fox": lo,hi=seen(54); a,b=int(lo*10),int(hi*10)+1; m=P[:,:,a:b,:2].sum(2); f=V[:,:,a:b].astype("f8").sum(2); X=P[:,:,a:b]; np.savez("pg_fox.npz",n=m/(b-a),f=avg(f,m[:,:,None,None]),out=1-X[...,:3].sum(-1).mean(-1),hy=X[...,2].mean(-1)); print("fox heights",a/10,b/10)
if part=="rest":
    z=np.load(S+"near_projectiles.npz"); A=z["full_shield"].astype("f8"); B=z["by_health"].astype("f8"); ks=[float(k) for k in z["kinds"]]; N=np.zeros((14,25,8,2)); F=np.zeros((14,25,8,4,12,2)); O=N.copy(); cn=np.zeros((14,2,8,300)); cf=np.zeros((14,4,2,8,300))
    for i,k in enumerate(KS[2:]):
        j=ks.index(k); lo,hi=seen(k); a,b=int(lo*2),int(np.ceil(hi*2-1e-6)); q=B[j,:,:,:2,a:b].sum(3); N[i]=q[...,0]; F[i]=avg(q[...,1:].reshape(25,8,2,4,12).transpose(0,1,3,4,2),N[i][:,:,None,None]); O[i]=B[j,:,:,:2,:,0].sum(3)
        cn[i]=A[j,:,:,:2,:,0].sum(0).transpose(1,0,2); cf[i]=A[j,:,:,:2,:,1:].sum(0).transpose(3,1,0,2)
        json.dump(heights(A[j,:,:,:2,:,0].transpose(2,0,1,3),A[j,:,:,:2,:,1:].transpose(4,2,0,1,3),B[j,:,:,:2,:,0].transpose(2,0,1,3),B[j,:,:,:2,:,1:].reshape(25,8,2,60,4,12).transpose(4,5,2,0,1,3)),open(f"ph_{i+2}.json","w"))
    np.savez("pg_rest.npz",n=N,f=F,all=O); np.savez("pc_rest.npz",n=cn,f=cf); print("share of the hits inside the heights seen",{KN[k]:round(float(N[i,...,0].sum()/O[i,...,0].sum()),2) for i,k in enumerate(KS[2:])})
if part=="join":
    a,b,r=[np.load(f"pg_{x}.npz") for x in("falco","fox","rest")]; u=lambda x,m=1000:np.clip(np.round(x*m),0,65535).astype("u2"); mx=r["n"].max((1,2,3),keepdims=True)
    o=dict(chars=[str(c) for c in np.load(S+"near_projectiles.npz")["characters"]],posts=[str(c) for c in np.load(S+"near_projectiles.npz")["stances"]],hk=[KN[k] for k in KS],seen=[seen(k) for k in KS],Y=[round(float(y),4) for y in a["Y"]],
      n=pk2(u(np.concatenate([np.stack([a["n"],b["n"]]),r["n"]/mx]),60000)),las=pk2(u(np.stack([a["f"],b["f"]]).transpose(0,5,1,2,3,4))),rest=pk2(u(r["f"].transpose(0,5,1,2,3,4))),adt=pk2(u(a["adt"].transpose(4,3,0,1,2))),
      more=[str(p) for p in np.load(S+"near_falco_more_stances.npz")["stances"]],mn=pk2(u(a["mn"],60000)),mf=pk2(u(a["mf"].transpose(4,0,1,2,3))),cat=pk(a["cat"]),bd=pk(a["bd"]),out=pk2(u(np.stack([a["out"],b["out"]]),60000)),hy=pk2(u(np.stack([a["hy"],b["hy"]]),60000)))
    print({k:round(len(v)/1000) for k,v in o.items() if isinstance(v,str)},"kB"); open(W+"sim-data.js","w",encoding="utf-8",newline="\n").write("window.DATA="+json.dumps(o)+";\n"); os.makedirs(W+"heights",exist_ok=True); t=0
    for i in range(16):
        s=f"(window.HEIGHTS=window.HEIGHTS||{{}})[{i}]="+open(f"ph_{['falco','fox'][i] if i<2 else i}.json").read()+";\n"; open(W+f"heights\\{i}.js","w",encoding="utf-8",newline="\n").write(s); t+=len(s); print(i,KN[KS[i]],o["seen"][i],round(len(s)/1000),"kB")
    print("sim-data",round(os.path.getsize(W+"sim-data.js")/1000),"kB, heights together",round(t/1e6,1),"MB")
    # the same results as plain tables, for the charts and for anybody who wants them
    c=[np.load(f"pc_{x}.npz") for x in("falco","fox","rest")]; hn=np.concatenate([c[0]["n"][None],c[1]["n"][None],c[2]["n"]]); hf=np.concatenate([c[0]["f"][None],c[1]["f"][None],c[2]["f"]]); hn/=hn.max((1,2,3),keepdims=True); hf=hf/np.concatenate([x[k].max((-3,-2,-1),keepdims=True).reshape(-1,1,1,1,1) for x,k in((c[0],"n"),(c[1],"n"),(c[2],"n"))])
    ix=[h-1 for h in H12]; N=np.concatenate([np.stack([a["n"],b["n"]]),r["n"]/mx]); F=np.concatenate([np.stack([a["f"],b["f"]])[...,ix,:],r["f"]]); nm=[KN[k] for k in KS]; m=np.load(S+"near_falco_more_stances.npz")
    np.savez_compressed(S+"simulation_windows.npz",projectiles=nm,characters=o["chars"],stances=o["posts"],techniques=F4,groups=["would hit","near miss"],shield_health=H12,shots=N.astype("f4"),frames=F.astype("f4"),laser_frames=np.stack([a["f"],b["f"]]).astype("f4"),
      height_from=np.round(np.arange(300)/10,1),height_shots=hn.astype("f4"),height_frames=hf.astype("f4"),heights_seen=o["seen"],adt_frames=a["adt"].astype("f4"),adt_shield_health=[60,45,30,15],finer_stances=o["more"],finer_shots=a["mn"].astype("f4"),finer_frames=a["mf"].astype("f4"),falco_heights=a["Y"],falco_group=(a["cat"]&15).astype("u1"),falco_normal_can=(a["cat"]>>4).astype("u1"),falco_shares=a["bd"])
    CN=lambda c:{"dr_mario":"Dr. Mario","mr_game_and_watch":"Mr. Game & Watch"}.get(c,c.replace("_"," ").title()); PN=["Standing, facing it","Standing, facing away","Crouching, facing it","Crouching, facing away","Dash toward it","Dash away","Run toward it","Run away"]; T=[]
    for w,g in(("would hit + near misses",[0,1]),("would hit only",[0]),("near misses only",[1])):
        n=N[...,g].sum(-1); v=np.divide((N[:,:,:,None,g]*F[...,0,:][...,g]).sum(-1),n[...,None],out=np.full(F.shape[:4],np.nan),where=n[...,None]>25/60000); 
        for k in range(16):
            for ci in[None]+list(range(25)):
                for si in[None]+list(range(8)): x=v[k][slice(None) if ci is None else [ci]][:,slice(None) if si is None else [si]]; T.append((nm[k],w,"average of 25" if ci is None else CN(o["chars"][ci]),"average of eight" if si is None else PN[si],*np.nanmean(x.reshape(-1,4),0).round(3)) if np.isfinite(x).any() else (nm[k],w,CN(o["chars"][ci]),PN[si],*[np.nan]*4))
    pd.DataFrame(T,columns="projectile shots_counted character stance normal zps adt49 adt94".split()).to_csv(S+"simulation_summary.csv",index=False,encoding="utf-8-sig"); print("simulation_windows.npz",round(os.path.getsize(S+"simulation_windows.npz")/1e6,1),"MB, summary rows",len(T))
if part=="types":
    z=np.load(S+"near_falco_real_heights.npz"); wy=[str(w) for w in z["ways"]]; m=np.load(S+"near_falco_more_stances.npz"); H=pd.read_csv(S+"falco_height_breakdown.csv"); Y=H.drop_duplicates("laser_id").sort_values("laser_id").height.to_numpy(); ty=(Y[:,None]>np.array([7.5,9.7,14.5,18])).sum(1) # the same cuts as simulator/js/heights.js: very low, low, mid, high, very high
    # every character and stance has its 47 lasers in a few bunches: same height type and same group. The page adds up the bunches that fit the choices
    P=z["shares"].astype(float); R=z["frames"][...,:2]; full=np.array([[wy.index(f"{t}|{h}") for h in range(1,61)] for t in F4]).ravel(); ad=np.array([[wy.index(f"adt{v}|{h}") for h in (60,45,30,15)] for v in range(43,141)]).ravel(); MP,MF=m["shares"].astype(float),m["frames"][...,:2]
    def bunches(P): # -> how many per character and stance, and [character, stance, type, group, which lasers]
        G=fit(P,Y); L=[(c,p,b,g,np.flatnonzero((ty==b)&(G[c,p]==g))) for c in range(P.shape[0]) for p in range(P.shape[1]) for b in range(5) for g in np.unique(G[c,p][ty==b])]; k=np.zeros(P.shape[:2],"u1"); [k.__setitem__((c,p),k[c,p]+1) for c,p,*_ in L]; return k,L
    u=lambda x,q:np.clip(np.round(np.stack(x)*q),0,65535).astype("u2"); O={}
    per=lambda f,x,j:f/np.where(np.round(x/len(j)*60000)>0,x,len(j)) # frames per laser that hits or nearly misses. At the edges of a dash a few near misses have frames but no amount: those are stored per laser of the bunch, and the page adds them to the near misses of the others
    k,L=bunches(P); one=[P[c,p][j,:2].sum(0) for c,p,b,g,j in L]; O.update(k=pk(k),ty=pk(np.array([b for _,_,b,_,_ in L],"u1")),gr=pk(np.array([g for *_,g,_ in L],"u1")),m=pk(np.array([len(j) for *_,j in L],"u1")),n=pk2(u([x/len(l[4]) for x,l in zip(one,L)],60000)),hy=pk2(u([P[c,p][j,2].mean() for c,p,b,g,j in L],60000)[None]),
      las=pk2(u([per(R[c,p][j][:,full].astype("f8").sum(0).reshape(4,60,2),x,j).transpose(2,0,1) for x,(c,p,b,g,j) in zip(one,L)],1000)),adt=pk2(u([per(R[c,p][j][:,ad].astype("f8").sum(0).reshape(98,4,2),x,j).transpose(2,1,0) for x,(c,p,b,g,j) in zip(one,L)],1000)))
    k2,L2=bunches(MP); two=[MP[c,p][j,:2].sum(0) for c,p,b,g,j in L2]; O.update(k2=pk(k2),ty2=pk(np.array([b for _,_,b,_,_ in L2],"u1")),gr2=pk(np.array([g for *_,g,_ in L2],"u1")),m2=pk(np.array([len(j) for *_,j in L2],"u1")),n2=pk2(u([x/len(l[4]) for x,l in zip(two,L2)],60000)),f2=pk2(u([per(MF[c,p][j].astype("f8").sum(0),x,j).transpose(2,0,1) for x,(c,p,b,g,j) in zip(two,L2)],1000)))
    A=fit(np.load(S+"near_lasers_by_height.npz")["falco_shares"].astype(float),np.arange(300)/10); O["at"]=pk(A) # the same groups for the height chart, every 0.1 units
    O["Y"]=[[round(float(Y[ty==b].min()),2),round(float(Y[ty==b].max()),2),int((ty==b).sum())] for b in range(5)]; print(O["Y"],len(L),"bunches,",len(L2),"in the finer stances",{k:round(len(v)/1000) for k,v in O.items()},"kB"); open(W+"falco-types.js","w",encoding="utf-8",newline="\n").write("window.TYPES="+json.dumps(O)+";\n")
    B=np.load(S+"simulation_windows.npz"); G=fit(P,Y); assert ((G&15)==B["falco_group"]).all() and ((G>>4)==B["falco_normal_can"]).all(); print("groups match the saved ones; how many of the 47 at 0.1 steps say the same:",round(float((A[:,:,np.round(Y*10).astype(int)]==G).mean()),3))

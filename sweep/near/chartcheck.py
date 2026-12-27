# runs draw_charts.py without saving pictures, records every number it draws, and compares with values worked out straight from the raw near_*.npz files.
# Run from the project folder. A group with no shots at all in a stance is skipped, as on the page: at the two ends of a dash the raw file has a few working frames for lasers that arrive just outside it
import sys, os, json, numpy as np, pandas as pd, pathlib
p=os.path.abspath("sweep/draw_charts.py"); s=open(p,encoding="utf-8").read(); s=s.replace('if __name__ == "__main__":','REC=[]; _d=dots\ndef dots(ax,rows,*a,**k): REC.append((ax.figure.texts[0].get_text(),ax.get_title(loc="left"),rows,k.get("hit"))); return _d(ax,rows,*a,**k)\nif True:')
import matplotlib; matplotlib.use('Agg'); import matplotlib.figure, matplotlib.backends.backend_pdf as bp; matplotlib.figure.Figure.savefig=lambda *a,**k:None
class NoPdf:
    def __init__(s,*a): pass
    def __enter__(s): return s
    def __exit__(s,*a): pass
    def savefig(s,*a,**k): pass
bp.PdfPages=NoPdf; pd.DataFrame.to_csv=lambda *a,**k:None
G={"__name__":"chk","__file__":p}; exec(compile(s,p,"exec"),G); REC=G["REC"]; W=G["W"]; HK=G["HK"]; HP=G["HP"]; C=G["C"]; CN=G["CN"]; PN=G["PN"]
S="data/sweep/"; T4=["digital","zps","adt49","adt94"]; H12=list(range(60,0,-5)); raw={}
z=np.load(S+"near_falco_real_heights.npz"); wy=[str(w) for w in z["ways"]]; assert [str(c) for c in z["characters"]]==C and [str(c) for c in z["stances"]]==HP; sh=z["shares"]; fr=z["frames"]
def per(n,f): # n c,p,g ; f c,p,...,g -> average over groups
    out={}
    for nm,g in(("both",[0,1]),("hit",[0])):
        a=n[...,g].sum(-1); b=(f*(n>1e-6).reshape(n.shape[:2]+(1,)*(f.ndim-3)+(2,)))[...,g].sum(-1); a=a.reshape(a.shape+(1,)*(b.ndim-2)); out[nm]=np.where(a>1e-9,b/np.maximum(a,1e-12),np.nan)
    return out
n=sh[...,:2].astype("f8").sum(2); ix=[[wy.index(f"{t}|{h}") for h in range(1,61)] for t in T4]; f=np.stack([fr[:,:,:,i][...,:2].astype("f8").sum(2) for i in ix],2); raw["Falco's laser"]=per(n,f) # c,p,t,60
ad=np.stack([np.stack([fr[:,:,:,wy.index(f"adt{v}|{h}")][...,:2].astype("f8").sum(2) for v in range(43,141)],2) for h in(60,45,30,15)],2); ADT=np.nanmean(per(n,ad)["both"],(0,1))
z=np.load(S+"near_lasers_by_height.npz"); lo,hi=W["heights_seen"][HK.index("Fox's laser")]; a,b=int(lo*10),int(hi*10)+1; raw["Fox's laser"]=per(z["fox_shares"][:,:,a:b,:2].astype("f8").sum(2),z["fox_frames"][:,:,a:b][...,:2].astype("f8").sum(2))
z=np.load(S+"near_projectiles.npz"); B=z["by_health"]; KN={48:"Mario's fireball",49:"Dr. Mario's pill",58:"Link's bomb",59:"Young Link's bomb",60:"Link's boomerang",61:"Young Link's boomerang",86:"Yoshi's egg",89:"Pikachu's Thunder Jolt",94:"Samus's Charge Shot",95.0:"Samus's homing missile",95.1:"Samus's super missile",99:"Peach's turnip",105:"Luigi's fireball",106:"Ice Climbers' ice block"}
for j,k in enumerate(z["kinds"]):
    nm=KN[round(float(k),1)]; lo,hi=W["heights_seen"][HK.index(nm)]; a,b=int(lo*2),int(np.ceil(hi*2-1e-6)); q=B[j,:,:,:2,a:b].astype("f8").sum(3); raw[nm]=per(q[...,0],q[...,1:].reshape(25,8,2,4,12).transpose(0,1,3,4,2)) # healths 60..5
full=lambda n,w="both":raw[n][w][...,59 if "laser" in n else 0]
D=[0.]; cnt=0; seen=set()
def cmp(x,y,tag):
    global cnt; d=np.nanmax(np.abs(np.asarray(x,float)-np.asarray(y,float))); cnt+=np.size(x); D.append(d); seen.add(tag.split(":")[0]); 
    if d>.0015: print("DIFF",tag,np.round(x,4),np.round(y,4))
m=np.load(S+"near_falco_more_stances.npz"); fs=[str(x) for x in m["stances"]]; fin=per(m["shares"][...,:2].astype("f8").sum(2),m["frames"][...,:2].astype("f8").sum(2)[...,0,:]); name2={CN(c):i for i,c in enumerate(C)}; st=[PN[p] for p in HP]
def stance(lbl,w):
    if lbl in st: return np.nanmean(full("Falco's laser",w)[:,st.index(lbl)],0)
    inv={v:k for k,v in PN.items()}; k=inv.get(lbl) or [q for q in fs if q[-2:].isdigit() and lbl==f"{PN[q[:-3]].replace(' it','')}, stick at {q[-2:]}%"][0]; return np.nanmean(fin[w][:,fs.index(k)],0)
for title,ax,rows,hit in REC:
    if title.startswith("ZPS has the bigger"): 
        for (nm,_,v),h in zip(rows,hit): cmp(v,np.nanmean(full(nm),(0,1)),"sim1:"+nm); e=np.nanmean(full(nm,"hit"),(0,1)); cmp(h,e[1]/e[0],"sim1 hit:"+nm)
    elif title.startswith("Every defending character against"):
        for (nm,_,v),h in zip(rows,hit): i=name2[nm]; cmp(v,np.nanmean(full("Falco's laser")[i],0),"sim2:"+nm); e=np.nanmean(full("Falco's laser","hit")[i],0); cmp(h,e[1]/e[0],"sim2 hit:"+nm)
    elif title.startswith("What you are doing"):
        for (nm,_,v),h in zip(rows,hit):
            if v is not None: cmp(v,stance(nm,"both"),"sim4:"+nm); e=stance(nm,"hit"); cmp(h,e[1]/e[0],"sim4 hit:"+nm)
    elif title in HK:
        e=full(title)
        for nm,_,v in rows: cmp(v,np.nanmean(e[:,st.index(nm)],0) if ax=="By what you are doing" else np.nanmean(e[name2[nm]],0),"sheet:"+title+" "+nm)
for k,nm in enumerate(HK): x,v=G["health"](k); cmp(v,np.nanmean(raw[nm]["both"],(0,1)),"health:"+nm)
cmp(G["ad"].T,ADT.T,"adt") if G["ad"].T.shape==ADT.T.shape else cmp(G["ad"],ADT,"adt")
t=pd.read_csv(S+"falco_height_totals.csv"); 
for p in range(8):
    mm,tot=G["ladder"](p); q=t.iloc[p::8]; assert (q.character==C).all(),p; cmp(tot,q[["overhead","hits","dps_can","dps_cannot","hits_too_high","hits_too_low"]].to_numpy(),f"ladder:{p}"); assert abs(mm.sum(-1)-1).max()<.012,abs(mm.sum(-1)-1).max()
c=pd.read_csv(S+"simulation_summary.csv",encoding="utf-8-sig"); c=c[(c.character=="average of 25")&(c.stance=="average of eight")]
for w,g in(("would hit + near misses","both"),("would hit only","hit")):
    for r in c[c.shots_counted==w].itertuples(): cmp([r.normal,r.zps,r.adt49,r.adt94],np.nanmean(full(r.projectile,g),(0,1)),"summary:"+r.projectile)
print(cnt,"numbers compared, largest difference",round(max(D),4),sorted(seen),len(REC),"dot panels")

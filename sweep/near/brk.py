# the laser height breakdown: 47 real heights per character and stance
import numpy as np, pandas as pd
from pack import C,PO,SP,D,heights
P=np.load("las_real.npz")["P"].astype(float); m=heights(); H=m[["laser_id","height"]].drop_duplicates().sort_values("laser_id").height.to_numpy(); e=.005
hit,near,hy=P[...,0],P[...,1],P[...,2]; dh,dn,dy,dr=[P[...,3+i] for i in range(4)]; zh=P[...,7]; dps=dh+dn+dy+dr; zps=P[...,7:11].sum(-1); T=hit+hy
lab=lambda x,of: np.where(of<e,"-",np.where(x>=.995*of,"always",np.where(x<e*np.maximum(of,1e-9),"never","sometimes")))
rows=[]; tot=[]
for i,c in enumerate(C):
    for j,s in enumerate(SP):
        h=hit[i,j]>=e; can=dps[i,j]>=e; ch=dh[i,j]>=e*np.maximum(hit[i,j],e); w=np.flatnonzero(can); hi,lo=(H[w].max(),H[w].min()) if len(w) else (np.nan,np.nan); no=h&~ch
        g=np.where(~h&(hy[i,j]>=e),"stopped by Link's shield",np.where(~h&can,"overhead, DPS can reflect",np.where(~h&(zps[i,j]>=e),"overhead, only ZPS can reflect",np.where(~h,"overhead, out of reach",np.where(ch,"hits, DPS can reflect",np.where(np.isnan(hi)|(H>hi),"hits, too high for DPS",np.where(H<lo,"hits, too low for DPS","hits, in a gap for DPS")))))))
        for k in range(47): rows.append((c,s,k+1,round(H[k],4),g[k],lab(hit[i,j],np.ones(47))[k],round(hit[i,j,k],3),round(hy[i,j,k],3),lab(dh[i,j],hit[i,j])[k],round(dh[i,j,k]/hit[i,j,k],3) if h[k] else np.nan,lab(zh[i,j],hit[i,j])[k],round(zh[i,j,k]/hit[i,j,k],3) if h[k] else np.nan,round(dps[i,j,k],3),round(zps[i,j,k],3)))
        n=lambda q:int(np.sum(g==q)); tot.append((c,s,int((~h&(hy[i,j]<e)).sum()),int(h.sum()),int((hit[i,j]>=.995).sum()),n("hits, DPS can reflect"),n("hits, too high for DPS"),n("hits, too low for DPS"),n("hits, in a gap for DPS"),int(can.sum()),int((~can).sum()),n("overhead, DPS can reflect"),n("overhead, only ZPS can reflect"),n("overhead, out of reach"),int((no&(zh[i,j]>=e)).sum()),n("stopped by Link's shield"),hi,lo,round(hit[i,j].sum(),1),round((dh[i,j]).sum(),1)))
d=pd.DataFrame(rows,columns="character stance laser_id height group hits share_hits share_links_shield dps_when_it_hits dps_share_when_it_hits zps_when_it_hits zps_share_when_it_hits dps_share_any zps_share_any".split()); t=pd.DataFrame(tot,columns="character stance overhead hits always_hits hits_dps_can hits_too_high hits_too_low hits_gap dps_can dps_cannot over_dps_can over_only_zps over_out_of_reach hits_dps_never_zps_can links_shield dps_top dps_bottom average_hits average_hits_dps".split())
d.to_csv("height_breakdown.csv",index=False); t.to_csv("height_totals.csv",index=False)
if __name__=="__main__":
    pd.set_option("display.width",260); print(t.groupby("stance",sort=False).mean(numeric_only=True).round(1).to_string()); print(t[t.stance==SP[0]].drop(columns="stance").to_string(index=False)); print(t[t.stance==SP[2]].drop(columns="stance").to_string(index=False))
    print("too low:",t[t.hits_too_low>0][["character","stance","hits_too_low"]].values.tolist()); print("gap:",t[t.hits_gap>0][["character","stance","hits_gap"]].values.tolist()); print("DPS never but ZPS can:",t.hits_dps_never_zps_can.sum(),"of",(t.hits_too_high+t.hits_too_low+t.hits_gap).sum(),"| too high",t.hits_too_high.sum(), "of standing",[int(t[t.stance==s][["hits_too_high","hits_dps_never_zps_can"]].sum().tolist()[k]) for s in SP[:1] for k in (0,1)])
    x=dh[hit>=e]/hit[hit>=e]; print("DPS share when it hits: always",(x>=.995).mean().round(3),"never",(x<e).mean().round(3),"quantiles",np.quantile(x,[.1,.25,.5,.75,.9]).round(2)); y=zh[hit>=e]/hit[hit>=e]; print("ZPS always",(y>=.995).mean().round(3),"never",(y<e).mean().round(3)); s=(hit>=e)&(hit<.995); print("heights that hit only sometimes, by stance",{SP[j]:round(s[:,j].sum(-1).mean(),1) for j in range(8)}); st=s[:,0].sum(-1); print("standing",dict(zip(C,st.tolist())))

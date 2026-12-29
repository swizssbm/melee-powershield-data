import cdplib,random; from cdplib import *; import numpy as np
M=os.path.join(HOME,r"."); cdplib.PAGE="file:///"+(M+"\\window-explorer\\index.html").replace("\\","/").replace(" ","%20"); z=np.load(M+"\\data\\sweep\\near_projectiles.npz"); A=z["full_shield"].astype("f8"); B=z["by_health"].astype("f8"); L=np.load(M+"\\data\\sweep\\near_lasers_by_height.npz"); fp=L["falco_shares"].astype("f8"); fv=L["falco_frames"][...,59,:2].astype("f8"); G=dict(both=[0,1],hit=[0],near=[1]); w=start()
try:
    time.sleep(2); w.js("LAND0=LAND=100;1") # the slider starts at 95: compare the raw results
    def go(k,c,p,lo,hi,g): return np.array([[np.nan if x is None else x for x in l] for l in w.js(f"(async()=>{{const s=(i,v)=>{{$(i).value=v}};s('kind',{k});s('def','{c}');s('post','{p}');s('lo',{lo});s('hi',{hi});document.querySelector('[name=count][value={g}]').checked=true;EX.curve=null;$('kind').dispatchEvent(new Event('change'));for(let i=0;i<200&&!EX.curve;i++)await new Promise(r=>setTimeout(r,50));return EX.curve.map(l=>l.map(x=>Number.isFinite(x)?x:null))}})()")])
    sl=lambda x,n:slice(None) if x=="avg" else slice(int(x),int(x)+1)
    for (k,j,c,p,lo,hi,g) in [(0,None,"avg","avg",60,60,"both"),(0,None,"13","0",60,60,"hit"),(2,1,"avg","avg",60,60,"both"),(2,1,"avg","avg",45,60,"both"),(12,6,"3","4",60,60,"both"),(12,6,"avg","2",20,40,"hit")]:
        v=go(k,c,p,lo,hi,g); cs,ps=sl(c,25),sl(p,8)
        if k==0: n=fp[cs,ps][...,G[g]].sum((0,1,3)); f=fv[cs,ps][...,G[g]].sum((0,1,4)).T
        elif lo==60: q=A[j][cs,ps][:,:,G[g]].sum((0,1,2)); n=q[:,0]; f=q[:,1:].T
        else:
            q=B[j][cs,ps][:,:,G[g]].sum((0,1,2)); n=q[:,0]; H=list(range(60,0,-5)); wt=np.zeros(12)
            for h in range(lo,hi+1): wt+=[np.interp(h,H[::-1],np.eye(12)[i][::-1]) for i in range(12)]
            f=(q[:,1:].reshape(-1,4,12)*(wt/(hi-lo+1))).sum(-1).T
        r=np.where(n>0,f/np.maximum(n,1e-9),np.nan); ok=np.isfinite(v[0])&(n>n.max()*.01); print(w.js("$('kind').selectedOptions[0].text"),c,p,lo,hi,g,"slots",int(ok.sum()),"average difference",np.abs(v-r)[:,ok].mean().round(4),"largest",np.abs(v-r)[:,ok].max().round(3))
finally: end()

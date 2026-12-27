# finished results -> data/sweep. groups: 0 would hit, 1 near miss, 2 stopped by Link's or Young Link's shield. Average = sum of frames / sum of amounts over the groups and heights wanted
import numpy as np, sys, os, json
from pack import C,PO,W1,W2,ks,D
O=D+"\\data\\sweep\\"; S=np.array(["would hit","near miss","link's shield"]); w=sys.argv[1]; hf=np.round(.05+.1*np.arange(300),2); F4=["digital","zps","adt49","adt94"]
if w=="real": z=np.load("las_real.npz"); f="near_falco_real_heights.npz"; np.savez_compressed(O+f,shares=z["P"],frames=z["R"][...,:3],characters=C,stances=PO,ways=[f"{t}|{h}" for t,h in W1],groups=S)
if w=="fine":
    f="near_lasers_by_height.npz"; a,b=np.load("las_falco.npz"),np.load("las_fox.npz"); np.savez_compressed(O+f,falco_shares=a["P"],falco_frames=a["V"],fox_shares=b["P"],fox_frames=b["V"],characters=C,stances=PO,heights=hf,techniques=F4,shield_health=np.arange(1,61),groups=S)
    for nm,x in (("falco",a),("fox",b)):
        P=x["P"].astype(float)[...,:3]; V=x["V"][:,:,:,:,59].astype(float)
        for g,k in (("both",[0,1]),("hit",[0])): v=np.nanmean(V[...,k].sum((2,4))/P[...,k].sum((2,3))[...,None],(0,1)); print(nm,"0.1 heights 0-30",g,v.round(2),round(v[1]/v[0],2),round(v[1]-v[0],2))
if w=="fly": z=np.load("fly_all.npz"); f="near_projectiles.npz"; np.savez_compressed(O+f,full_shield=z["A"],by_health=z["B"].astype("f4"),kinds=ks,characters=C,stances=PO,heights=hf,techniques=F4,shield_health=[60,55,50,45,40,35,30,25,20,15,10,5],groups=S)
print(f,round(os.path.getsize(O+f)/1e6,1),"MB")

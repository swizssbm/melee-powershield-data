# puts the frames from realrun.py into all.npy (character x moment x technique, in the order of all2.pkl). A moment without recorded frames keeps the number it had. Then run attempts.py
import json,os,shutil,numpy as np,pandas as pd
C=sorted(json.load(open("attrs.json"))); V=np.load("all.npy"); ix=np.load("real/rows.npy"); a=pd.read_pickle("all2.pkl"); assert V.shape[:2]==(len(C),len(a)); old=V.copy()
for i,c in enumerate(C):
    n=np.load(f"real/{c}.npy"); assert n.shape==(len(ix),V.shape[2]) and not np.isnan(n).any(),c; V[i,ix]=n
if not os.path.exists("all_before.npy"): shutil.copy("all.npy","all_before.npy")
np.save("all.npy",V); w=a.p/a.p.sum(); print("moments",len(a),"kept as they were",len(a)-len(ix),"| average frames, first two techniques:",np.round(np.einsum("cst,s->t",old,w)[:2]/len(C),3),"->",np.round(np.einsum("cst,s->t",V,w)[:2]/len(C),3))

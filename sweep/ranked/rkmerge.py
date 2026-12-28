# joins the tables of rkrows.py's parts. usage: rkmerge.py <name>_<part> ... (parts that were there before first and in the same order, so that rkreal.py keeps what it has) -> the same files in this folder; rkq/<k>.json in order and rkq_from.json (the first moment of each)
import json,pickle,sys,os,glob,shutil,pandas as pd
P=[f"rows/{x}" for x in sys.argv[1:]]; J={f:[] for f in ("pr_rk_9.json","tx_9.json","ts_9.json","zz_zip_9.json","rkz_9.json")}; bt={}; M=[]; g=0; shutil.rmtree("rkq",ignore_errors=True); os.makedirs("rkq"); at=[]; n=0; k=0
for p in P:
    for f in J:
        x=json.load(open(p+"/"+f))
        if f in ("pr_rk_9.json","zz_zip_9.json"): g+=x[0] if f[0]=="p" else 0; x=x[1]
        J[f]+=x
    bt.update(pickle.load(open(p+"/btns_9.pkl","rb"))); m=pd.read_pickle(p+"/moments.pkl"); M.append(m); a=0
    for i in range(len(glob.glob(p+"/rkq/*.json"))): os.link(f"{p}/rkq/{i}.json",f"rkq/{k}.json"); at.append(n+a); a+=8000; k+=1
    n+=len(m)
for f,x in J.items(): json.dump([g,x] if f in ("pr_rk_9.json","zz_zip_9.json") else x,open(f,"w"))
pickle.dump(bt,open("btns_9.pkl","wb")); m=pd.concat(M,ignore_index=True)
from scanio import sides
e=((m["rank"]=="")|(m.arank=="")).to_numpy(); print("a side without a name",int(e.sum())); z=[sides(p,[a,b]) for p,a,b in zip(m.pair[e],m["rank"][e],m.arank[e])]; m.loc[e,"rank"]=[x[0] for x in z]; m.loc[e,"arank"]=[x[1] for x in z]; assert (m["rank"]!="").all() and (m.arank!="").all()
m.to_pickle("moments.pkl"); json.dump(at,open("rkq_from.json","w")); print("games",g,"moments",n,"sets",k,"same moment twice",int(m.duplicated(["file","i","n"]).sum())); print(m.kind.value_counts().to_dict())

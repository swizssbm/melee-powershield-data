import json,re,os,pandas as pd
from sit import load; from sitjson import rows
Z=__import__("zlist").ZL()
d,_=load(); n0=len(d); d=d[d.kind==55].drop_duplicates(["who","s0","fr","x" if "x" in d else "dx","h","n"]); R=[r for r in rows(d) if abs(r["cvy"])<1e-6 and abs(r["cv"]-5)<1e-3 and r["type"] in ("reflected","blocked","bounced","hit") and r["lag"]<=1 and (r["s"] in (14,15,16,17,18,20,21,39,40,41,42,43) or 70<=r["s"]<=74)]
for r in R:
    r["from"]=r["X"]-5*(r["k"]-1); r["set"]=None
    if r["src"]=="zip": m=re.search(r"set-(\d+)",os.path.basename(Z[int(r["file"][1:6])][0])); r["set"]=m[1] if m else None; r["name"]=os.path.basename(Z[int(r["file"][1:6])][1])
print(len(R)); json.dump(R,open("match55.json","w"))

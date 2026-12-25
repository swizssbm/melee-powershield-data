import json,re,os
from sit import load; from sitjson import rows
Z=__import__("zlist").ZL(); d,_=load(); k={(a,b):c for a,b,c in zip(d.file,d.n,d.i)}; x=d[d.kind==54]; print(len(x)); A=rows(x); import collections; print(collections.Counter((round(r["cv"],1),abs(r["cvy"])<1e-3) for r in A).most_common(5), collections.Counter(r["type"] for r in A))
R=[r for r in A if abs(r["cvy"])<1e-3 and abs(r["cv"]-7)<.01 and r["lag"]<=1 and r["type"] in ("reflected","blocked","bounced","hit") and (r["s"] in (14,15,16,17,18,20,21,39,40,41,42,43) or 70<=r["s"]<=74)]
for r in R:
    r["from"]=r["X"]-7*(r["k"]-1); r["port"]=k.get((r["file"],r["n"])); r["set"]=None
    if r["src"]=="zip": m=re.search(r"set-(\d+)",os.path.basename(Z[int(r["file"][1:6])][0])); r["set"]=m[1] if m else None
print(len(R),collections.Counter(r["who"] for r in R)); json.dump(R,open("match54.json","w"))

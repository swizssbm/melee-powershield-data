import json,re
import arcchk
Z=__import__("zlist").ZL(); P=json.load(open("ports.json")); o=[]
for src in ("own","zip"):
    D=[r for f in sorted(__import__("glob").glob(f"fly_{src}_[0-9].json")) for r in json.load(open(f))]
    for i,r in enumerate(D):
        q=dict(r); 
        if q["press"] not in ("digital","zps","adt"): q["press"]="digital"
        z=arcchk.norm(i,q)
        if not z: continue
        m=re.search(r"set-(\d+)",Z[int(r["f"][1:6])][0]) if src=="zip" else None
        o.append(dict(z[1],who=z[0],kind=r["kind"],ist=r["ist"],src=src,file=r["f"],port=r["i"],n=r["n"],own=r["ok"],set=m[1] if m else None,rpress=r["press"]))
json.dump(o,open("arcrows.json","w")); print(len(o))

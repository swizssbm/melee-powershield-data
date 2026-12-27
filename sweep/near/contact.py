# the height each real projectile was at when it reached the defender (not when the button was pressed)
import json,glob,numpy as np,pandas as pd,collections,sys
O=sys.argv[1]; R=[]; ty=collections.Counter()
for g in sorted(glob.glob(O+"/fly_own_[0-9].json")+glob.glob(O+"/fly_zip*_[0-9].json")+glob.glob(O+"/fly_zip_[0-9].json")):
    for r in json.load(open(g)):
        j=r["j"]; p=r["path"]; ty[(r["type"])]+=1; a=p[16+j] if 0<=16+j<len(p) else 0; b=p[15+j] if 0<=15+j<len(p) else 0
        if not a: continue
        b=b or a; k=95.1 if r["kind"]==95 and r["ist"]==1 else r["kind"]; R.append((k,r["f"],r["i"],r["n"],j,(a[1]+(a[1] if a[4] else b[1]))/2,(p[16] or p[17] or a)[1],r["type"],r["ch"]))
d=pd.DataFrame(R,columns="k f i n j at press type ch".split()).drop_duplicates(["f","i","n"]); d.to_csv("contact.csv" if len(sys.argv)<3 else sys.argv[2],index=False); print(len(d),ty)
print(d.groupby("k").apply(lambda q:pd.Series(dict(n=len(q),lo=q["at"].quantile(.01),q5=q["at"].quantile(.05),med=q["at"].median(),q95=q["at"].quantile(.95),hi=q["at"].quantile(.99),press_lo=q.press.quantile(.01),press_hi=q.press.quantile(.99))),include_groups=False).round(1).to_string())

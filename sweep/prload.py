import json,glob,pandas as pd,numpy as np
COLS="f i n ch press v up s0 hp hold kind oc j how age jage jdel aage dy dx os ldx ly who tb v2 pre prev adist".split()
def load(s=""):
    L=[]
    for p in glob.glob(f"pr_*_[0-9]{s}.json"):
        d=pd.DataFrame(json.load(open(p))[1],columns=COLS); d["src"]=p.split("_")[1]; L.append(d)
    return pd.concat(L,ignore_index=True)

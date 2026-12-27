# what really happened to each press, and whether ZPS on the same frame would have reflected it
import os,numpy as np,pandas as pd
from impact import answers
TY={"digital":1,"held":1,"zps":2,"adt":3,"late":3}
NAME=["","normal","zps","adt","failed_zps"]
def outcomes(R):
    """1 normal, 2 ZPS, 3 ADT, 4 a ZPS try whose two buttons didn't land on the same frame; +8 it worked, +16 ZPS works on that frame. Also which button came first and how many frames apart"""
    A=answers(); L=pd.read_pickle("likely.pkl"); ZN={os.path.basename(q[0])+"|"+q[1]:f"z{i:05d}.slp" for i,q in enumerate(__import__("zlist").ZL())}
    H={(ZN.get(a,a),b):(A[(a,b)] if (a,b) in A else (pr,"reflected" if h=="reflected" else "fail",False),pr,zt,tag,gap) for a,b,pr,h,zt,tag,gap in zip(L.f,L.n,L.press,L.how,L.zt,L.tag,L.gap)}; got=[H.get(x) for x in zip(R.file,R.n)]
    ty=lambda x:4 if x[2] and x[1]!="zps" else TY.get(x[0][0],0)
    return np.array([0 if x is None else ty(x)+(8 if x[0][1]=="reflected" else 0)+(16 if x[0][2] else 0) for x in got]),["" if x is None or ty(x)!=4 else "Z" if x[3][0]=="Z" else "digital" for x in got],[0 if x is None or ty(x)!=4 else int(x[4]) for x in got]

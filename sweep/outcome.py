# what really happened to each press, and whether ZPS on the same frame would have reflected it
import os,numpy as np,pandas as pd
from impact import answers
TY={"digital":1,"held":1,"zps":2,"adt":3,"late":3}
def outcomes(R):
    """1 normal, 2 ZPS, 3 ADT; +4 it worked, +8 ZPS works on that frame"""
    A=answers(); L=pd.read_pickle("likely.pkl"); ZN={os.path.basename(q[0])+"|"+q[1]:f"z{i:05d}.slp" for i,q in enumerate(__import__("zlist").ZL())}
    H={(ZN.get(a,a),b):(A[(a,b)] if (a,b) in A else (pr,"reflected" if h=="reflected" else "fail",False)) for a,b,pr,h in zip(L.f,L.n,L.press,L.how)}; got=[H.get(x) for x in zip(R.file,R.n)]
    return np.array([0 if x is None else TY.get(x[0],0)+(4 if x[1]=="reflected" else 0)+(8 if x[2] else 0) for x in got])

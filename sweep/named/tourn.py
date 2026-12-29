# the tournament sets (every zipped set but the first Cody Schwab zips) as z<number>.slp, singles between two people
import os,json,zipfile,sys,collections as C
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,os.path.abspath("../cody"))
from zlist import ZL; from rkheads import head
OUT=os.path.abspath("../zdata"); H={}; no=C.Counter(); op={}
for i,(z,n) in enumerate([r[:2] for r in ZL()]):
    if os.path.basename(os.path.dirname(z))=="other replays": continue
    if z not in op: op.clear(); op[z]=zipfile.ZipFile(z)
    d=op[z].read(n); assert len(d)<80e6; h=head(d[:2200],len(d))
    if not h or h["ty"].count(0)!=2 or h["ty"].count(3)!=2: no[str(h and h["ty"])]+=1; continue
    b=f"z{i:05d}.slp"; open(OUT+"\\"+b,"wb").write(d); H[b]=h
json.dump(H,open("heads_tourn.json","w")); print(len(H),"left out",no)

# is_teams and number of players from the start of every replay that has a press in the list (only the first few hundred bytes are read)
import json,os,struct,zipfile,sys,pickle,time
from prload import *
O=sys.argv[1]; D=os.environ.get("PS_REPLAYS",".")+"\\"; T=time.time(); need=set(load().f); where={}
for r in json.load(open(O+"/out/allfiles.json")): p=D+r.replace("/","\\"); where.setdefault(os.path.basename(p),p)
import glob
for z in sorted(glob.glob("zips[23].json")):
    for r in json.load(open(z)): where[os.path.basename(r[0])+"|"+r[1]]=(r[0],r[1])
R={}; zc={}; miss=0
def head(w):
    if isinstance(w,str):
        with open(w,"rb") as h: return h.read(900)
    if w[0] not in zc: zc.clear(); zc[w[0]]=zipfile.ZipFile(w[0])
    with zc[w[0]].open(w[1]) as h: return h.read(900)
for f in sorted(need,key=lambda f:str(where.get(f))):
    if f not in where or not (isinstance(where[f],tuple) or os.path.exists(where[f])): miss+=1; continue
    b=head(where[f]); k=b.find(b"raw[$U#l")
    if k<0: miss+=1; continue
    o=k+12; o+=1+b[o+1]
    if b[o]!=0x36: miss+=1; continue
    g=o+5; types=[b[g+0x60+0x24*i+1] for i in range(4)]; R[f]=(b[g+8],sum(t in(0,1) for t in types))
pickle.dump(R,open("teams.pkl","wb")); import collections; print(len(R),"missing",miss,"zip/own x (teams,players)",collections.Counter((("zip" if "|" in f else "own"),)+v for f,v in R.items()),round(time.time()-T))

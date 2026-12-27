# buttons and trigger from 8 frames before to 8 frames after every press in the list, read straight from the replays
import sys, json, os, struct, zipfile, collections, time, numpy as np, pickle
part,parts=int(sys.argv[1]),int(sys.argv[2]); SP=sys.argv[3]; D=os.environ.get("PS_REPLAYS",".")+"\\"; T=time.time()
from prload import *
d=load(); d["b"]=d.tb.where(d.tb.notna(),d.j); d=d[(d.b>=-1.5)&(d.b<16)]; need=collections.defaultdict(list)
for f,i,n in zip(d.f,d.i,d.n): need[f].append((int(i),int(n)))
where={}
for r in json.load(open(SP+"/out/allfiles.json")): p=D+r.replace("/","\\"); where.setdefault(os.path.basename(p),p)
import glob
for z in glob.glob("zips*.json"):
    for r in json.load(open(z)): where[os.path.basename(r[0])+"|"+r[1]]=(r[0],r[1])
fs=sorted(need)[part::parts]; miss=0; out={}; zc={}
def read(w):
    if isinstance(w,str): return open(w,"rb").read()
    if w[0] not in zc: zc.clear(); zc[w[0]]=zipfile.ZipFile(w[0])
    return zc[w[0]].read(w[1])
for f in fs:
    if f not in where: miss+=1; continue
    b=read(where[f]); k=b.find(b"raw[$U#l"); 
    if k<0: miss+=1; continue
    L=struct.unpack(">i",b[k+8:k+12])[0]; o=k+12; end=o+L if L>0 else len(b); size={}
    if b[o]!=0x35: miss+=1; continue
    q=b[o+1]
    for a in range(o+2,o+1+q,3): size[b[a]]=struct.unpack(">H",b[a+1:a+3])[0]
    o+=1+q; want=set()
    for i,n in need[f]:
        for u in range(n-8,n+9): want.add((u-123,i))
    pre={}
    while o<end:
        c=b[o]; s=size.get(c)
        if s is None: break
        if c==0x37 and not b[o+6]:
            fr=int.from_bytes(b[o+1:o+5],"big",signed=True)
            if (fr,b[o+5]) in want: pre[(fr,b[o+5])]=(struct.unpack(">I",b[o+0x2D:o+0x31])[0],round(struct.unpack(">f",b[o+0x29:o+0x2D])[0]*140),struct.unpack(">H",b[o+0x31:o+0x33])[0])
        o+=1+s
    for i,n in need[f]: out[(f,i,n)]=[pre.get((u-123,i)) for u in range(n-8,n+9)]
pickle.dump(out,open(f"btns_{part}.pkl","wb")); print(part,"files",len(fs),"missing",miss,"presses",len(out),round(time.time()-T),"s")

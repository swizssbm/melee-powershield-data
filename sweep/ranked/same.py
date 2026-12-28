# ranked games that are already in our replays: same seed, characters and stage, then the same controller inputs frame by frame
import json,collections,struct,sys,zipfile,glob,os
S=os.environ.get("RK_LISTS",".")+"/"; DATA=os.environ.get("RK_DATA","../rkdata"); name=sys.argv[1]; A=json.load(open(S+f"h_{name}.json")); O=json.load(open(S+"h_ours.json")); key=lambda h:(h["seed"],tuple(h["ch"]),h["stage"])
def ev(b):
    i=b.find(b"raw[$U#l"); o=i+12; sz={}; q=b[o+1]; R={}
    for a in range(o+2,o+1+q,3): sz[b[a]]=struct.unpack(">H",b[a+1:a+3])[0]
    o+=1+q
    while o<len(b) and b[o] in sz:
        if b[o]==0x37: R[(struct.unpack(">i",b[o+1:o+5])[0],b[o+5])]=b[o+0x19:o+0x31]
        o+=1+sz[b[o]]
    return R
I=collections.defaultdict(list); [I[key(h)].append(n) for n,h in O.items() if h]; hits=[(n,m) for n,h in A.items() if h for m in I.get(key(h),[])]; out=[]; print("same seed, characters and stage:",len(hits))
for n,m in hits:
    if m.startswith("own|"): b=open(os.path.join(os.environ.get("PS_REPLAYS","."),m[4:]),"rb").read()
    else: _,z,f=m.split("|",2); b=zipfile.ZipFile(next(r[0] for r in __import__("zlist").ZL() if os.path.basename(r[0])==z)).read(f)
    x,y=ev(open(os.path.join(DATA,name,n),"rb").read()),ev(b); c=set(x)&set(y); s=sum(x[k]==y[k] for k in c); print(n,m,"frames",len(x),len(y),"same inputs",round(s/max(1,len(c)),3)); out+= [n] if s/max(1,len(c))>.9 else []
json.dump(out,open(S+f"dup_{name}.json","w")); print("really the same game:",len(out))

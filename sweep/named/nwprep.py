# after unpacking: Cody Schwab's files get "cs_" in front (other folders have replays with the same names), games that are there twice or that we already have go out -> files.json (what to scan), games.json (who played)
import os,json,collections as C,struct,sys
sys.path.insert(0,os.path.abspath("../cody")); CD=os.path.abspath("../codydata"); ZD=os.path.abspath("../zdata")
H=json.load(open("../cody/heads_cody.json")); [os.rename(f"{CD}\\{b}",f"{CD}\\cs_{b}") for b in H if os.path.exists(f"{CD}\\{b}")]; assert all(os.path.exists(f"{CD}\\cs_{b}") for b in H); H={"cs_"+b:h for b,h in H.items()}; T=json.load(open("heads_tourn.json")); key=lambda h:(h["seed"],tuple(h["ch"]),h["stage"])
def ev(p):
    b=open(p,"rb").read(); o=b.find(b"raw[$U#l")+12; sz={}; q=b[o+1]; R={}
    for a in range(o+2,o+1+q,3): sz[b[a]]=struct.unpack(">H",b[a+1:a+3])[0]
    o+=1+q
    while o<len(b) and b[o] in sz:
        if b[o]==0x37: R[(struct.unpack(">i",b[o+1:o+5])[0],b[o+5])]=b[o+0x19:o+0x31]
        o+=1+sz[b[o]]
    return R
path=lambda n:(CD if n[:3]=="cs_" else ZD)+"\\"+n; A={**H,**T}; I=C.defaultdict(list); [I[key(h)].append(n) for n,h in A.items()]; out=[]; diff=0
for k,L in I.items():
    if len(L)<2: continue
    E=[ev(path(n)) for n in L]
    for i in range(1,len(L)):
        for j in range(i):
            c=set(E[i])&set(E[j]); s=sum(E[i][x]==E[j][x] for x in c)/max(1,len(c))
            if len(c)>200 and s>.9: out.append(L[i]); print("same game",L[j],len(E[j]),L[i],len(E[i]),round(s,3)); break
        else: diff+=1
print("twins",len(out),"same seed but another game",diff)
# the ranked collection has no names: could some of these be in it?
R={}
for g in ("rest","falco","dr","df","pf","pr","xr","xf","yr","yf","zr","zf"):
    for n,h in json.load(open(f"../rk/heads_{g}.json")).items():
        if "bad" not in h: R.setdefault(key(h),[]).append((n,h))
hits=[(n,[(x[0],x[1].get("size"),x[1]["v"]) for x in R[key(h)]],h["size"],h["v"],h["mid"],[h["codes"]]) for n,h in A.items() if key(h) in R]; print("same seed, characters and stage as a ranked game",len(hits)); [print(x) for x in hits[:12]]; json.dump(hits,open("maybe_ranked.json","w"))
O=json.load(open("../rk/h_ours.json")); own=C.defaultdict(list); [own[key(h)].append(n) for n,h in O.items() if h and n.startswith("own")]; print("same as one in the older replays",sum(key(h) in own for h in A.values()))
use=[path(n) for n in A if n not in out]; json.dump(use,open("files.json","w")); json.dump({n:h for n,h in A.items() if n not in out},open("games.json","w")); print("to scan",len(use),"Cody",sum("cs_" in p for p in use))

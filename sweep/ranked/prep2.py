# which games of a group to use: every game once (it can be in both players' character folders), singles between two people, and none we already have.
# usage: python -I prep2.py <group: dr|df|pr|pf = diamond or platinum, all but Falco's folders or Falco's> -> use_<group>.json (full paths), heads_<group>.json (name -> archive, players, ranks ...)
import os,sys,json,collections,time,concurrent.futures as cf; DATA=os.environ.get("RK_DATA","../rkdata"); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from heads import head
G=["rest","falco","dr","df","pf","pr","xr","xf","yr","yf","zr","zf"]; g=sys.argv[1]; T=time.time(); R=dict(d="diamond-diamond",p="platinum-platinum",x="master-diamond",y="master-platinum",z="diamond-platinum")[g[0]]; A=sorted(f[5:-5] for f in os.listdir(".") if f.startswith("list_") and f.endswith(".json") and R in f and "YLINK" not in f and ("FALCO" in f)==(g[1]=="f")); DIRS=[x for x in os.listdir(DATA) if R in x]
have={}; sh={}
for o in [o for o in G if o!=g and os.path.exists(f"heads_{o}.json")]:
    H=json.load(open(f"heads_{o}.json")); have.update(H); sh.update({h["sha"]:n for n,h in H.items()})
seen={}; rep=[0,0]; F=[]
for a in A:
    for n,size,sha in json.load(open(f"list_{a}.json")):
        if n in have or n in seen: rep[0]+=1; assert (have.get(n) or seen.get(n))["sha"]==sha,("same name, other game",n); continue
        if sha in sh: rep[1]+=1; continue
        q=[x for x in DIRS if x.rsplit("_",1)[1]==a.rsplit("_",1)[1] and os.path.exists(os.path.join(DATA,x,n))]; sh[sha]=n; seen[n]=dict(arc=q[0],sha=sha,size=size); F.append((n,os.path.join(DATA,q[0],n)))
print(g,len(A),"archives,",len(F),"different games, repeats by name",rep[0],"by content",rep[1])
def one(x):
    with open(x[1],"rb") as f: return x[0],head(f.read(2200),os.path.getsize(x[1]))
with cf.ThreadPoolExecutor(8) as ex:
    for n,h in ex.map(one,F): seen[n].update(h or dict(bad=1))
C=collections.Counter; ok=[h for h in seen.values() if "bad" not in h]; print("unreadable",len(seen)-len(ok),"versions",C(h["v"] for h in ok).most_common(8)); print("player types",C(tuple(sorted(h["ty"])) for h in ok).most_common(6)); print("names",C(n for h in ok for n in (h["names"] or ["-"])).most_common(8))
O=json.load(open("h_ours.json")); key=lambda h:(h["seed"],tuple(h["ch"]),h["stage"]); I=collections.defaultdict(list); [I[key(h)].append(n) for n,h in O.items() if h]; hits=[(n,I[key(h)]) for n,h in seen.items() if "bad" not in h and key(h) in I]; print("same seed, characters and stage as one of ours",len(hits),hits[:5]); json.dump(hits,open(f"maybe_ours_{g}.json","w"))
k=C(key(h) for h in ok); print("same seed, characters and stage inside",sum(v-1 for v in k.values()))
use=[p for n,p in F if "bad" not in seen[n] and seen[n]["ty"].count(0)==2 and seen[n]["ty"].count(3)==2]; json.dump(use,open(f"use_{g}.json","w")); json.dump(seen,open(f"heads_{g}.json","w")); print("to use",len(use),"by rank",C(os.path.basename(p).rsplit("-",1)[0] for p in use),"by archive character",C(seen[os.path.basename(p)]["arc"].rsplit("_",2)[0] for p in use),round(time.time()-T),"s")

# which games of a group to use: every game once (it can be in both players' character folders), singles between two people, and none we already have.
# usage: python -I prep.py <group: rest|falco> -> use_<group>.json (full paths), heads_<group>.json (name -> archive, players, ranks ...)
import os,sys,json,collections,time,concurrent.futures as cf; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); DATA=os.environ.get("RK_DATA","../rkdata"); from heads import head
g=sys.argv[1]; T=time.time(); A=sorted(f[5:-5] for f in os.listdir(".") if f.startswith("list_") and "master" in f or f.startswith("list_YLINK")); A=[a for a in A if a!="falco_mm_a2" and a.startswith("FALCO")==(g=="falco")]
have={}; sh={}
if g=="falco":
    H=json.load(open("heads_rest.json")); have={n:h for n,h in H.items()}; sh={h["sha"]:n for n,h in H.items()}
seen={}; rep=[0,0]; F=[]
for a in A:
    for n,size,sha in json.load(open(f"list_{a}.json")):
        if n in have or n in seen: rep[0]+=1; assert (have.get(n) or seen.get(n))["sha"]==sha,("same name, other game",n); continue
        if sha in sh: rep[1]+=1; continue
        sh[sha]=n; seen[n]=dict(arc=a,sha=sha,size=size); F.append((n,os.path.join(DATA,a,n)))
print(g,len(A),"archives,",len(F),"different games, repeats by name",rep[0],"by content",rep[1])
def one(x):
    with open(x[1],"rb") as f: return x[0],head(f.read(2200),os.path.getsize(x[1]))
with cf.ThreadPoolExecutor(8) as ex:
    for n,h in ex.map(one,F): seen[n].update(h or dict(bad=1))
C=collections.Counter; ok=[h for h in seen.values() if "bad" not in h]; print("unreadable",len(seen)-len(ok),"versions",C(h["v"] for h in ok).most_common(8)); print("player types",C(tuple(sorted(h["ty"])) for h in ok).most_common(6)); print("names",C(n for h in ok for n in (h["names"] or ["-"])).most_common(8))
O=json.load(open("h_ours.json")); key=lambda h:(h["seed"],tuple(h["ch"]),h["stage"]); I=collections.defaultdict(list); [I[key(h)].append(n) for n,h in O.items() if h]; hits=[(n,I[key(h)]) for n,h in seen.items() if "bad" not in h and key(h) in I]; print("same seed, characters and stage as one of ours",len(hits),hits[:5]); json.dump(hits,open(f"maybe_ours_{g}.json","w"))
k=C(key(h) for h in ok); print("same seed, characters and stage inside",sum(v-1 for v in k.values()))
use=[p for n,p in F if "bad" not in seen[n] and seen[n]["ty"].count(0)==2 and seen[n]["ty"].count(3)==2]; json.dump(use,open(f"use_{g}.json","w")); json.dump(seen,open(f"heads_{g}.json","w")); print("to use",len(use),"by rank",C(os.path.basename(p).rsplit("-",1)[0] for p in use),"by archive character",C(seen[os.path.basename(p)]["arc"].rsplit("_",2)[0] for p in use),round(time.time()-T),"s")

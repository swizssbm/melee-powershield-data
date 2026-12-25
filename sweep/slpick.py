import json,random,collections
R=json.load(open("arcrows.json")); random.seed(7); by=collections.defaultdict(list)
DM={49:8,48:6,105:6,58:7,59:7,60:7,61:7,64:8,65:8,86:12,89:10,94:12,95:12,99:8,106:5,122:4}
for r in R:
    k=r["kind"]; 
    if k==95: k=(95,r["ist"])
    if sum(1 for p in r["f"] if p)>=28: by[k].append(r)
O=[]
for k,L in by.items():
    if len(L)<15: continue
    random.shuffle(L); seen=set(); n=0
    for r in L:
        a=r["f"][16] or r["f"][17]; b=r["f"][15]
        if not a or not b: continue
        g=(round(a[1]/4),round((a[1]-b[1])/.5),round((a[0]-b[0])/.5))
        if g in seen: continue
        seen.add(g); O.append(dict(kind=k if isinstance(k,int) else k[0],ist=r["ist"],dmg=5 if r["kind"]==95 and r["ist"]==0 else DM.get(r["kind"],5),f=r["f"])); n+=1
        if n>=16: break
print(len(O),collections.Counter((o["kind"],o["ist"]) for o in O)); json.dump(O,open("slide.json","w"))

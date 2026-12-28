# the same game uploaded twice (once by each player, for example) has other bytes and another name but the same inputs. usage: python -I twins2.py <name> <group,group> -> twins_<group>.json, the names to leave out
import json,sys,collections,struct,os; DATA=os.environ.get("RK_DATA","../rkdata"); g=sys.argv[1]; H={}; [H.update(json.load(open(f"heads_{x}.json"))) for x in sys.argv[2].split(",")]
def ev(p):
    b=open(p,"rb").read(); o=b.find(b"raw[$U#l")+12; sz={}; q=b[o+1]; R={}
    for a in range(o+2,o+1+q,3): sz[b[a]]=struct.unpack(">H",b[a+1:a+3])[0]
    o+=1+q
    while o<len(b) and b[o] in sz:
        if b[o]==0x37: R[(struct.unpack(">i",b[o+1:o+5])[0],b[o+5])]=b[o+0x19:o+0x31]
        o+=1+sz[b[o]]
    return R
I=collections.defaultdict(list); [I[(h["seed"],tuple(h["ch"]),h["stage"])].append(n) for n,h in H.items()]; out=[]; inp={}
for k,L in I.items():
    if len(L)<2: continue
    P=[os.path.join(DATA,H[n]["arc"],n) for n in L]
    if not all(map(os.path.exists,P)): print("gone",L); continue
    E=[ev(p) for p in P]
    for i in range(1,len(L)):
        for j in range(i):
            c=set(E[i])&set(E[j]); s=sum(E[i][x]==E[j][x] for x in c)/max(1,len(c))
            if s>.9: out.append(L[i]); print(L[j][:30],L[i][:30],"frames",len(E[j]),len(E[i]),"same",round(s,3)); break
        else: print("different games",k,L)
json.dump(out,open(f"twins_{g}.json","w")); print("twins to leave out",len(out))

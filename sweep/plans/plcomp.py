# the numbers on the simulation page's "Should you stand, crouch or dash?" against out/*.json, worked out separately from planpack.py and planview.js. Needs pl_out_<jump>.json (plcheck.py). usage: plcomp.py <melee-ps folder> <jump 0-4>
import json,re,sys,numpy as np
M=sys.argv[1]; JUMP=int(sys.argv[2]); J=open(M+"/simulator/js/timings.js",encoding="utf-8").read(); U=np.array(json.loads(re.search(r"USED=(\[.*?\])",J).group(1)),float)
C="bowser captain_falcon donkey_kong dr_mario falco fox ganondorf ice_climbers jigglypuff kirby link luigi mario marth mewtwo mr_game_and_watch ness peach pichu pikachu roy samus sheik young_link zelda".split(); X={}
for c in C:
    for p in json.load(open(f"out/{c}_{JUMP}.json"))["out"]: X[c,p["kind"],p["late"],p["sp"],p["t"],p["g"]]=p
W=[np.ones(49)/49,U/U.sum(),np.isin(range(49),[4,7,11])/3,np.array([4<=i<16 for i in range(49)])/12]; OF=[49-(JUMP>2),0,3,12];
if JUMP>2: W=[np.r_[0,w[1:]]/w[1:].sum() for w in W]
L=.95; S=[30,40,50,60,70,80,90]; n=0; B={}; worst=0
def bad(k,*a): B.setdefault(k,[]).append(a)
def val(c,i,late,g,t,m):
    p=X.get((c,i,late if i>1 else 0,S.index(g),t,m))
    if p is None: return None
    A=[W[m]@np.array(v)/100 for v in p["A"]]; s=sum(A); A=[x/s for x in A]; j=p["j"][0]; ov=W[m]@np.array(p["over"])/100
    if t==1: Z=[W[m]@np.array(v)/100 for v in p["Z"]]; A=[L*x+(1-L)*y/sum(Z) for x,y in zip(A,Z)]; j=L*j+(1-L)*p["jz"][0]
    return A,ov,j,p
num=lambda s: float(re.search(r"[\d.]+",s).group())
for o in json.load(open(f"pl_out_{JUMP}.json",encoding="utf-8")):
    m=o["m"]; who=C if o["ch"]=="avg" else [C[int(o["ch"])]]
    for i,r in enumerate(o["rows"]):
        V=[val(c,i,o["late"],o["gap"],o["t"],m) for c in who]; V=[v for v in V if v]; n+=1
        if not V or 'Not possible' in r:
            if V or 'Not possible' not in r: bad('possible',r,len(V))
            continue
        A=np.mean([v[0] for v in V],0); ov=np.mean([v[1] for v in V]); x=float(re.search(r"([\d.]+)(%| of \d+) reflected",r)[1]); y=100*A[0] if m==1 else A[0]*OF[m]; n+=1
        if abs(x-y)>(.8 if m==1 else .05+OF[m]*.003): bad("reflected",r,y)
        for k,w in ((1,"fly past"),(2,"hit your shield"),(3,"hit you(?!r)")):
            g=re.search(r"(\d+)% "+w+r"(?! without)",r); n+=1
            if abs((float(g[1]) if g else 0)-100*A[k])>1.05: bad("split",r,w,100*A[k])
        n+=1; f=float(re.findall(r"(\d+)%",r)[-1]); 
        if abs(f-100*ov)>1.05: bad("over",r,100*ov)
        if len(who)==1:
            q=V[0][3]; n+=1
            if f"press on frame {q['F']}" not in r or (i>1 and f"dash on frame {q['D']}" not in r): bad("frames",r,q["D"],q["F"])
    for z,cell in enumerate(o["three"]):
        i,t=divmod(z,4); js=[X[k]["j"][0] for c in C if (k:=(c,i,o["late"] if i>1 else 0,S.index(o["gap"]),t,2)) in X]
        if not js or 'too close' in cell:
            if js or 'too close' not in cell: bad('three possible',cell,len(js))
            continue
        a=sum(j>.995 for j in js); s=sum(j<=.995 and round(200*j)>0 for j in js); n+=1; g=[int(v) for v in re.findall(r"\d+",cell)]
        if g[0]!=a or (g[2] if len(g)>2 else 0)!=s: bad("three",cell,a,s)
    if o["ch"]=="avg":
        for c,row in zip(C,o["table"][1:]):
            for i,cell in enumerate(row[1:]):
                q=val(c,i,o["late"],o["gap"],o["t"],m); n+=1
                if q is None or cell=='–':
                    if q or cell!='–': bad('table possible',c,i,cell)
                    continue
                A,ov,j,p=q; v=num(cell) if re.match(r"[\d.]",cell) else 100. if cell.startswith("Always") else 0.; y=100*j if m==2 else 100*A[0] if m==1 else A[0]*OF[m]
                if abs(v-y)>(1.05 if m in (1,2) else .05+OF[m]*.006): bad("table",c,i,cell,y)
print("numbers checked",n,"different",{k:len(v) for k,v in B.items()}); [print(k,v[:3]) for k,v in B.items()]

# compares dolphin.py's windows with the ones measured in Dolphin
import os; HOME=os.environ.get("PS_HOME",".")
import json,csv,collections as C
D={k:v for i in (0,1) for k,v in json.load(open(f"dol_{i}.json")).items()}; W={}
for r in csv.DictReader(open(os.path.join(HOME,r"data\windows_corrected.csv"),encoding="utf-8")):
    if r["posture"]=="stand": f0=int(r["first_laser_frame"] or 0); W[(r["character"],int(r["laser_id"]),r["technique"])]={f0+i for i,c in enumerate(r["frames_O_x"]) if c=="O"} if r["first_laser_frame"] else set()
T=["digital","zps","adt49","adt94"]; same=n=0; A=C.defaultdict(C.Counter); B=C.defaultdict(C.Counter); off=C.Counter()
for ch,(p,m,tim) in D.items():
    for q,t in enumerate(T):
        for a,(i,b,ff) in enumerate(tim):
            mine={p[q*49+a]+k for k in range(16) if m[q*49+a]>>k&1}; real={f+b+16 for f in W[(ch,i,t)]}; n+=1; same+=mine==real; off[len(mine)-len(real)]+=1
            for x in mine: A[t][x]+=1/len(D)
            for x in real: B[t][x]+=1/len(D)
print(len(D),"characters, windows identical",same,"of",n,"difference in frames",sorted(off.items()))
for t in T: print(t,"mine peak",max((round(v,2),k) for k,v in A[t].items()),"Dolphin peak",max((round(v,2),k) for k,v in B[t].items()),"total",round(sum(A[t].values()),1),round(sum(B[t].values()),1))

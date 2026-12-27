# The recorded frames around every real press in all2.pkl: 70 before it and 3 after, the projectile's path, what happened, and what the exact simulator says. -> hist_<part>.json
# usage: hist.py <port> <part> 3 low for parts 0 to 2 (about a minute), then hist.py <port> 3 4 low for the few the replay page doesn't list as attempts. PS_LIST = allfiles.json
import sys; part,parts=int(sys.argv[2]),int(sys.argv[3])
import cdplib; from cdplib import *; import zipfile,pandas as pd; from zlist import ZL
cdplib.PAGE="file:///"+os.getcwd().replace("\\","/")+"/page.html"; D=os.environ.get("PS_REPLAYS",".")+"\\"; T=time.time(); H=70
SL=['mario','fox','captain_falcon','donkey_kong','kirby','bowser','link','sheik','ness','peach','ice_climbers','nana','pikachu','samus','yoshi','jigglypuff','mewtwo','luigi','marth','zelda','young_link','dr_mario','falco','pichu','mr_game_and_watch','ganondorf','roy']
by={}
for r in json.load(open(os.environ["PS_LIST"])): by.setdefault(os.path.basename(r.replace("/","\\")),r)
Z=ZL(); want={}
for f,n,w,s in zip(*[pd.read_pickle("all2.pkl")[c] for c in ("file","n","who","src")]): want.setdefault((s,f),set()).add(f"{int(n)}|{SL.index(w)}")
if os.path.exists("real55.json"): # more presses for the check only: every one against a level laser, whatever its likelihood
    for r in json.load(open("real55.json")): want.setdefault((r["src"],r["file"]),set()).add(f"{r['n']}|{SL.index(r['who'])}")
if part==3: # usage: hist.py <port> 3 4 : only what the others did not find (missing)
    got={(r["src"],r["f"],f"{r['n']}|{r['ch']}") for k in range(3) for r in json.load(open(f"hist_{k}.json"))}; want={k:{x for x in v if (*k,x) not in got} for k,v in want.items()}; want={k:v for k,v in want.items() if v}; part,parts=0,1; name=3
else: name=part
L=sorted(want)[part::parts]; tmp=os.getcwd()+f"\\th_{part}"; os.makedirs(tmp,exist_ok=True); out=[]; zf={}
try:
    w=start(); w.s.settimeout(250); w.js(open("hist.js",encoding="utf-8").read())
    for k in range(0,len(L),20):
        Q=[]; made=[]
        for s,f in L[k:k+20]:
            if s=="own": Q.append(D+by[f].replace("/","\\"))
            else:
                z=Z[int(f[1:6])]; p=tmp+"\\"+f
                if z[0] not in zf: zf.clear(); zf[z[0]]=zipfile.ZipFile(z[0])
                open(p,"wb").write(zf[z[0]].read(z[1])); Q.append(p); made.append(p)
        files(w,Q); src={f:s for s,f in L[k:k+20]}
        for x in json.loads(w.js(f"HIST({json.dumps({f:sorted(want[(s,f)]) for s,f in L[k:k+20]})},{H})")): x["src"]=src[x["f"]]; out.append(x)
        for p in made: os.remove(p)
        if (k//20)%15==0: print(part,k,len(L),len(out),round(time.time()-T),flush=True)
finally: end()
json.dump(out,open(f"hist_{name}.json","w")); print(part,"done",len(out),"wanted",sum(len(want[x]) for x in L),round(time.time()-T)); os.rmdir(tmp)

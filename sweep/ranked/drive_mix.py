# the mixed-rank archives (mix_files.json): for each rank pair, all characters but Falco (r), then Falco (f): unpack when downloaded -> list -> look for games uploaded twice -> scan -> rows -> remove this script's own unpacked copies.
# x = Master and Diamond, y = Master and Platinum, z = Diamond and Platinum. Steps that are done are skipped, so it can be started again
import subprocess,os,json,time,sys,shutil,glob,concurrent.futures as cf
RK=os.path.abspath(os.environ.get("RK_LISTS","../rk")); DATA=os.path.abspath(os.environ.get("RK_DATA","../rkdata")); D=os.environ["RK_ARCHIVES"]; H0=os.path.dirname(os.path.abspath(__file__)); W=os.getcwd(); PY=sys.executable; T=time.time(); ENV={**os.environ,"PYTHONUTF8":"1","OPENBLAS_NUM_THREADS":"1"}
PAIR=dict(x="master-diamond",y="master-platinum",z="diamond-platinum"); FL=json.load(open(RK+r"\mix_files.json"))
def need(g): return sorted((f.split("/")[1][:-7] for f in FL if PAIR[g[0]] in f and f.startswith("FALCO")==(g[1]=="f")),key=lambda n:FL[n.split("_"+PAIR[g[0]])[0]+"/"+n+".tar.gz"][0])
say=lambda *a:print(time.strftime("%H:%M"),round(time.time()-T),*a,flush=True); free=lambda:shutil.disk_usage("C:\\").free/1e9
def state():
    try: return json.load(open(RK+r"\dlmix.json"))
    except Exception: return {}
def run(a,cwd,log,env=None):
    with open(f"{W}\\mix_{log}.txt","w",encoding="utf-8") as f: r=subprocess.run([PY]+a,cwd=cwd,stdout=f,stderr=subprocess.STDOUT,env={**ENV,**(env or {})})
    t=open(f"{W}\\mix_{log}.txt",encoding="utf-8").read().strip(); say(log,"exit",r.returncode,"|",t[-420:].replace("\n"," / "))
    if r.returncode: sys.exit(1)
def unpack(n):
    out=f"{RK}\\list_{n}.json"; f=n.split("_"+[p for p in PAIR.values() if p in n][0])[0]+"/"+n+".tar.gz"
    if os.path.exists(out) and os.path.isdir(f"{DATA}\\{n}"): return n+" already unpacked"
    if free()<35: return n+" FAILED no room"
    q=subprocess.run([PY,"-I",H0+r"\unpack2.py",f"{D}\\{n}.tar.gz",DATA,n,out],capture_output=True,text=True); return n+" | "+(q.stdout.split("\n")[0] if q.returncode==0 else "FAILED "+q.stderr[-300:])
def group(g):
    if all(os.path.exists(f"{W}\\rows\\{g}_{i}\\moments.pkl") for i in range(3)): say(g,"done before"); return
    with cf.ThreadPoolExecutor(3) as ex:
        for r in ex.map(unpack,need(g)):
            say(r)
            if "FAILED" in r: ex.shutdown(cancel_futures=True); sys.exit(1)
    if not os.path.exists(f"{RK}\\use_{g}.json"):
        run(["-I",H0+r"\prep2.py",g],RK,"prep_"+g); both=g if g[1]=="r" else g[0]+"r,"+g; run(["-I",H0+r"\twins2.py",g,both],RK,"twins_"+g); tw=set(json.load(open(f"{RK}\\twins_{g}.json"))); u=json.load(open(f"{RK}\\use_{g}.json")); k=[p for p in u if os.path.basename(p) not in tw]; json.dump(k,open(f"{RK}\\use_{g}.json","w")); say(g,"games to scan",len(k),"left out as uploaded twice",len(u)-len(k),"free GB",round(free()))
    e={**ENV,"FILES":f"{RK}\\use_{g}.json"}
    for go in range(3):
        L=[subprocess.Popen([PY,"rkall.py",str(9741+i),str(i),"3",g,"low"],cwd=W,env=e,stdout=open(f"{W}\\mix_scan_{g}_{i}.txt","a"),stderr=subprocess.STDOUT) for i in range(3)]; c=[p.wait() for p in L]; say(g,"scan",c)
        if not any(c): break
    if any(c): sys.exit(1)
    L=[]
    for i in range(3): os.makedirs(f"{W}\\rows\\{g}_{i}",exist_ok=True); L.append(subprocess.Popen([PY,"rkrows.py",f"{g}:{i}"],cwd=W,env={**e,"RKOUT":f"rows/{g}_{i}"},stdout=open(f"{W}\\mix_rows_{g}_{i}.txt","w"),stderr=subprocess.STDOUT))
    c=[p.wait() for p in L]; say(g,"rows",c,[open(f"{W}\\mix_rows_{g}_{i}.txt").read().strip()[-330:] for i in range(3)])
    if any(c): sys.exit(1)
def clean(g): # only folders unpack2.py made for this group. Games with Falco stay until his own archives have been compared with them
    A=need(g)+(need(g[0]+"r") if g[1]=="f" else []); H=json.load(open(f"{RK}\\heads_{g}.json")) if g[1]=="r" else {}
    for n in A:
        d=f"{DATA}\\{n}"
        if not os.path.isdir(d): continue
        if g[1]=="f": shutil.rmtree(d,ignore_errors=True)
        else:
            for f in os.listdir(d):
                if 20 not in H.get(f,{}).get("ch",[]): os.remove(os.path.join(d,f))
    say("removed the unpacked copies of",g,"free GB",round(free()))
if __name__=="__main__":
    for g in sys.argv[1:] or ("xr","xf","yr","yf","zr","zf"): group(g); clean(g)
    say("ALL DONE")

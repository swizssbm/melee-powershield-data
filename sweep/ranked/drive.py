# unpack -> list -> scan -> rows for the four new groups, one after the other: dr, df (diamond), then pf, pr (platinum). Logs in drive_*.txt
import subprocess,os,json,time,sys,shutil,glob
RK=os.path.abspath(os.environ.get("RK_LISTS","../rk")); DATA=os.path.abspath(os.environ.get("RK_DATA","../rkdata")); H=os.path.dirname(os.path.abspath(__file__)); W=os.getcwd(); PY=sys.executable; T=time.time(); LOW=subprocess.BELOW_NORMAL_PRIORITY_CLASS
P=dict(DOC=(4,5),FALCO=(6,),ICE_CLIMBERS=(1,2),LINK=(5,),PEACH=(1,3),SAMUS=(3,4))
def need(g): r="diamond-diamond" if g[0]=="d" else "platinum-platinum"; return [f"{c}_{r}_a{n}" for c in P for n in (range(1,7) if g[0]=="d" else P[c]) if (c=="FALCO")==(g[1]=="f")]
say=lambda *a:print(round(time.time()-T),*a,flush=True)
def run(a,cwd,log,env=None):
    with open(f"{W}\\drive_{log}.txt","w",encoding="utf-8") as f: r=subprocess.run([PY]+a,cwd=cwd,stdout=f,stderr=subprocess.STDOUT,env={**os.environ,"PYTHONUTF8":"1","OPENBLAS_NUM_THREADS":"1",**(env or {})})
    t=open(f"{W}\\drive_{log}.txt",encoding="utf-8").read().strip(); say(log,"exit",r.returncode,"|",t[-350:].replace("\n"," / ")); 
    if r.returncode: sys.exit(1)
def group(g,tw):
    while not all(os.path.exists(f"{RK}\\list_{n}.json") for n in need(g)): time.sleep(5)
    say(g,"unpacked"); time.sleep(2)
    if not os.path.exists(f"{RK}\\use_{g}.json"): run(["-I",H+r"\prep2.py",g],RK,"prep_"+g)
    if tw: run(["-I",H+r"\twins2.py",g[0],tw],RK,"twins_"+g[0])
    e={**os.environ,"FILES":f"{RK}\\use_{g}.json","PYTHONUTF8":"1"}
    for go in range(3):
        L=[subprocess.Popen([PY,"rkall.py",str(9741+i),str(i),"3",g,"low"],cwd=W,env=e,stdout=open(f"{W}\\drive_scan_{g}_{i}.txt","a"),stderr=subprocess.STDOUT) for i in range(3)]; c=[p.wait() for p in L]; say(g,"scan",c)
        if not any(c): break
    if any(c): sys.exit(1)
    L=[]; 
    for i in range(3): os.makedirs(f"{W}\\rows\\{g}_{i}",exist_ok=True); L.append(subprocess.Popen([PY,"rkrows.py",f"{g}:{i}"],cwd=W,env={**e,"RKOUT":f"rows/{g}_{i}","OPENBLAS_NUM_THREADS":"1"},stdout=open(f"{W}\\drive_rows_{g}_{i}.txt","w"),stderr=subprocess.STDOUT))
    say(g,"rows",[p.wait() for p in L],[open(f"{W}\\drive_rows_{g}_{i}.txt").read().strip()[:260] for i in range(3)])
def clean(r): # only the copies unpack2.py made
    for d in glob.glob(f"{DATA}\\*_{r}_a?"): shutil.rmtree(d,ignore_errors=True)
    say("removed the unpacked copies of",r,"free GB",round(shutil.disk_usage("C:\\").free/1e9))
if __name__=="__main__":
    group("dr",None); group("df","dr,df"); clean("diamond-diamond")
    # the Platinum archives are unpacked with unpack2.py meanwhile, once the Diamond copies are gone
    group("pr",None); group("pf","pr,pf"); clean("platinum-platinum"); say("ALL DONE")

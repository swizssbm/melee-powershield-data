# unpacks a group of ranked archives, 4 at once, biggest first. usage: python -I unpackall.py <group: rest|falco>
import subprocess,sys,os,json,time,concurrent.futures as cf
S=os.environ.get("RK_LISTS","."); DATA=os.environ.get("RK_DATA","../rkdata"); D=os.environ["RK_ARCHIVES"]; T=time.time()
A=[os.path.join(D,f) for f in os.listdir(D) if f.endswith(".tar.gz")]
A=[a for a in A if (os.path.basename(a).startswith("FALCO"))==(sys.argv[1]=="falco")]; A.sort(key=os.path.getsize,reverse=True)
def one(a):
    n=os.path.basename(a)[:-7]; dst=os.path.join(DATA,n); out=os.path.join(S,"list_"+n+".json")
    if os.path.exists(out) and os.path.isdir(dst): return n+" already there"
    os.makedirs(dst,exist_ok=True)
    r=subprocess.run([sys.executable,"-I",os.path.join(os.path.dirname(os.path.abspath(__file__)),"unpack.py"),a,dst,out],capture_output=True,text=True)
    return n+" | "+(r.stdout.split("\n")[0] if r.returncode==0 else "FAILED "+r.stderr[-300:])
with cf.ThreadPoolExecutor(4) as ex:
    for x in ex.map(one,A): print(round(time.time()-T),x,flush=True)
print("all done",round(time.time()-T))

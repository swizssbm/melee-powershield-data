import os; HOME=os.environ.get("PS_HOME",".")
from rule import *
import glob
TOUCH=["hit","blocked","bounced","reflected"]; BOOM=[60,61]
def new(d,laser=6,slow=5,fox=4,late=0,react=16):
    t,k=d.t,d.kind; ok=pd.Series(False,index=d.index); u=(d.up==1)&d.how.isin(TOUCH)&(t>=-1.5)
    ok|=u&(k==55)&(t<laser+.5)&~(d.jage<react); ok|=u&(k==55)&d.sh&(t>=laser+.5)&(d.g>=17.5); ok|=u&(k==54)&(t<fox+.5); ok|=u&k.isin(SLOW)&(t<slow+.5)&(d.aage>=react)
    l=(d.lateby>=1)&(d.lateby<=late); ok|=l&((k==55)|(k.isin(SLOW)&(d.aage-d.lateby>=react))); return ok
def old(d): return (d.up==1)&d.how.isin(TOUCH)&(d.j>=0)&(d.j<=15)|((d.up==0)&(d.j==0)&(d.how=="hit"))
NAME={}
def answers():
    A={}
    for f in glob.glob("zz_zip_*.json"):
        for r in json.load(open(f))[1]: A[(r[0],r[2])]=(r[3],r[5],r[7]=="reflected")
    c=pd.read_csv(os.path.join(HOME,r"data\powershield_attempts.csv"),encoding="utf-8-sig",usecols=["replay","replay_frame","pressed","what_happened","answer"])
    for r in c.itertuples(): A[(r.replay,r.replay_frame+123)]=("digital" if r.pressed=="Normal" else "zps" if r.pressed=="ZPS" else "adt",{"reflected":"reflected"}.get(r.what_happened,"fail"),r.answer=="works")
    return A
GR={"Falco's lasers":[55],"Fox's lasers":[54],"Pills":[49],"Missiles":[95],"Turnips":[99],"Bombs":[58,59],"Boomerangs":BOOM,"Ice blocks":[106],"All slower ones":SLOW}
if __name__=="__main__":
    d=prep(); A=answers(); off=[(r.f,r.n) for r in d.head(3).itertuples()]; print(off,list(A)[:2]); hit=[(f,n) in A for f,n in zip(d.f,d.n)]; print("matched",sum(hit),"of answers",len(A)); d["old"]=hit; d["new"]=new(d)
    d["kindA"]=[A[k][0] if k in A else p for k,p in zip(zip(d.f,d.n),d.press)]; d["ok"]=[A[k][1]=="reflected" if k in A else False for k in zip(d.f,d.n)]; d["z"]=[A[k][2] if k in A else False for k in zip(d.f,d.n)]
    d.to_pickle("rule.pkl"); x=d[d.new&~d.old&(d.up==1)]; print("new but not in the old list, shield up:",x.groupby(["src","kind"]).size().sort_values(ascending=False).head(8).to_dict(),x.t.describe().round(1).to_dict(),x.how.value_counts().to_dict())
    N=d[d.kindA.isin(["digital","held"])]
    for src in ("own","zip"):
        print("==",src,"normal presses: old successes/failures, ZPS would have worked % of failures | new")
        for g,k in GR.items():
            s=N[(N.src==src)&N.kind.isin(k)]; o=[]
            for r in ("old","new"): q=s[s[r]]; f=q[~q.ok]; o.append(f"success {q.ok.mean()*100:4.0f}% of {len(q):5d}, ZPS works on {f.z.mean()*100:4.0f}% of {len(f):5d} failures")
            f=s[s.new&~s.ok]; o.append(f"without late: {f[f.up==1].z.mean()*100:.0f}% of {int((f.up==1).sum())}"); print(f"{g:16s}"," | ".join(o))

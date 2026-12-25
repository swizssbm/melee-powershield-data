# turns the raw results into the files the page and the charts use
import os; HOME=os.environ.get("PS_HOME",".")
from weigh import *
import os,zlib,base64
OUT=os.path.join(HOME,r"data\sweep"); os.makedirs(OUT,exist_ok=True)
R=pd.read_pickle("all.pkl"); V=np.load("all.npy"); FA=(R.kind==55).to_numpy()
PO="stand_front stand_back crouch_front crouch_back crouch_down stand_up walk_slow_to walk_mid_to walk_fast_to walk_slow_away walk_mid_away walk_fast_away turn_to_face turn_away landing_front landing_back dash_to dash_away run_to run_away teeter_front teeter_back".split()
ST=[f"{a}_{v}" for a in ("dash_to","dash_away") for v in (80,85,90,95)]+[f"{a}_{v}" for a in ("run_to","run_away") for v in (65,75,85,95)]
T1=["digital","zps"]+[f"adt{43+i}" for i in range(98)]; HP1=[5,10,15,20,25,30,35,40,45,50,55,60]; T2=["digital","zps","adt49","adt94","adt70","adt140"]
def post(r):
    s,to=r.s,"to" if r.face<0 else "away"; fb="front" if r.face<0 else "back"
    if s==14: return "stand_"+fb
    if s==39: return "crouch_down"
    if s==40: return "crouch_"+fb
    if s==41: return "stand_up"
    if s in (15,16,17): return f"walk_{ {15:'slow',16:'mid',17:'fast'}[s]}_{to}"
    if s==18: f=r.face if r.fr<=1 else -r.face; return "turn_to_face" if f>0 else "turn_away"
    if s==20: return "dash_"+to
    if s==21: return "run_"+to
    return "landing_"+fb
R["post"]=[post(r) for r in R.itertuples()]
G=np.stack([np.stack([np.load(f"grid/{c}.{p}.npy") for p in PO]) for c in C]); print("grid",G.shape)            # char x posture x laser x way
GS=np.stack([np.stack([np.load(f"grid/{c}.{p}.npy") for p in ST]) for c in C])
if not os.path.exists(OUT+r"\falco_tables.npz"): np.savez_compressed(OUT+r"\falco_tables.npz",frames=G.astype("f2"),partial_stick=GS.astype("f2"),characters=C,postures=PO,partial_stick_postures=ST,ways=np.array([f"{t}|{h}" for t in T1 for h in HP1]+[f"{t}|{h}" for t in T2 for h in range(1,61)]))
LAS=json.load(open(OUT+r"\..\..\analysis\lasers.json"))["rows"] if os.path.exists(OUT+r"\..\..\analysis\lasers.json") else None
Y=np.array([float(next(v for k,v in r.items() if k.lower() in("height","y","laser_height"))) for r in sorted(LAS,key=lambda r:int(r["laser_id"]))]); print(len(Y),Y.min(),Y.max())
F=R[FA].reset_index(drop=True); W,pool=weights(F); li=np.abs(F.y.to_numpy()[:,None]-Y[None]).argmin(1); pi=F.post.map({p:i for i,p in enumerate(PO)}).to_numpy()
over=np.average(F.y>Y.max()+1,weights=F.p); print("real lasers above the short hop range",round(over,3))
S=np.zeros((25,22,47)); 
for c in range(25): np.add.at(S[c],(pi,li),W[c])
PS=S.sum(2); base=np.zeros(47); np.add.at(base,li,pool); L=np.zeros((22,47)); np.add.at(L,(pi,li),pool); n=np.bincount(pi,weights=F.p,minlength=22); L=np.array([ (L[p]/max(L[p].sum(),1e-9)*n[p]+base*60)/(n[p]+60) for p in range(22)])
real=np.einsum("cplw,pl->cpw",G,L); even=G.mean(2); print({p:round(float(PS.mean(0)[i]),3) for i,p in enumerate(PO)})
n1=len(T1)*12
def out(a): h=a[...,n1:].reshape(25,-1,6,60)[:,:,:4]; t=a[...,:n1].reshape(25,-1,100,12)[:,:,2:][...,[2,5,8,11]]; return h,t
h0,t0=out(real); h1,t1=out(even); sr=np.einsum("cplw,l->cpw",GS,base); 
stick=sr[...,:n1].reshape(25,16,100,12)[:,:,[T1.index(t) for t in ("digital","zps","adt49","adt94")],11]
np.savez_compressed(OUT+r"\real_situations_windows.npz",frames=V.astype("f2"),characters=C,techniques=T)
from outcome import outcomes
o=outcomes(R); R["technique"]=[["","normal","zps","adt"][x&3] for x in o]; R["it_worked"]=np.where(o==0,"",np.where(o&4,"yes","no")); R["zps_would_have_worked"]=np.where(o==0,"",np.where(o&8,"yes","no"))
R.drop(columns=["set_"]).rename(columns=dict(who="defender_character",p="attempt_likelihood",old="counted_by_the_old_rule",own="attacker_character",dname="defender",delo="defender_elo",aname="attacker",aelo="attacker_elo",stage="major_top_n",set="lucky_stats_set",s="action_state",fr="action_frame",w="speed_share",sx="stick_x",hp="shield_health",v="trigger",y="height",post="posture")).to_csv(OUT+r"\real_situations.csv",index=False,encoding="utf-8-sig")
np.savez("page.npz",h0=h0,h1=h1,t0=t0,t1=t1,PS=PS,stick=stick); R.drop(columns=["technique","it_worked","zps_would_have_worked"]).to_pickle("all2.pkl"); print(h0.shape,t0.shape,stick.shape,[round(os.path.getsize(OUT+"\\"+f)/1e6,1) for f in os.listdir(OUT)])

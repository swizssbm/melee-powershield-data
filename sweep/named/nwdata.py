# the replays with player names (Cody Schwab's folder and the tournament sets) for the real replays page and the tables.
# usage: nwdata.py join -> all2.pkl and all.npy (every simulated moment with its likelihood, players and outcome), then nwdata.py page <melee-ps> -> match-data.js, real_situations.csv, real_situations_windows.npz, press_likelihoods.csv, and match-health.js when health/ is there
import sys,os,json,pickle,zlib,base64,time,numpy as np,pandas as pd; W=sys.argv[1]; A=sys.argv[2:]; sys.argv=["x","11597"]; T0=time.time()
import impact,glob
def answers():
    R={}
    for f in glob.glob("zz_zip_*.json"):
        for r in json.load(open(f))[1]: R[(r[0],r[2])]=(r[3],r[5],r[7]=="reflected")
    return R
impact.answers=answers
import outcome; outcome.answers=answers
from outcome import outcomes,NAME
from weigh import C,T,adtmix
from timing import grids,fit,chance,A0,B0
KN={55:"Falco's laser",54:"Fox's laser",49:"Dr. Mario's pill",95.0:"Samus's homing missile",95.1:"Samus's super missile",94:"Samus's Charge Shot",99:"Peach's turnip",58:"Link's bomb",59:"Young Link's bomb",60:"Link's boomerang",61:"Young Link's boomerang",64:"Link's arrow",65:"Young Link's arrow",106:"Ice Climbers' ice block",107:"Ice Climbers' Blizzard",86:"Yoshi's egg",48:"Mario's fireball",105:"Luigi's fireball",89:"Pikachu's Thunder Jolt",91:"Pichu's Thunder Jolt",50:"Kirby's cutter",66:"Ness's PK Fire",122:"Game & Watch's sausage",93:"Samus's bomb"}
PO="stand_front stand_back crouch_front crouch_back crouch_down stand_up walk_slow_to walk_mid_to walk_fast_to walk_slow_away walk_mid_away walk_fast_away turn_to_face turn_away landing_front landing_back dash_to dash_away run_to run_away teeter_front teeter_back".split()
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
if W=="join":
    from people import person
    m=pd.read_pickle("moments.pkl").reset_index(drop=True); K=len(json.load(open("rkq_from.json"))); V=np.stack([np.concatenate([np.load(f"rkreal/{k}_{c}.npy") for k in range(K)]) for c in C]); assert V.shape[:2]==(25,len(m)),V.shape
    L=pd.read_pickle("likely.pkl"); k={(f,i,n):x for f,i,n,x in zip(L.f,L.i,L.n,zip(L.p,L.u,L.grp,L.zt))}; g=[k.get(x) for x in zip(m.file,m.i,m.n)]; have=np.array([x is not None for x in g])&~m.kind.isin([88]).to_numpy(); ok=have&np.isfinite(V[:,:,0]).all(0)
    print("moments",len(m),"| not among the scored presses",int((~have).sum()),"| no answer",int((have&~ok).sum()),"| scored attempts",round(L.p.sum()),"in moments",round(sum(x[0] for x,o in zip(g,ok) if o)))
    R=m[ok].reset_index(drop=True); R["p"],R["u"],R["grp"],R["zt"]=zip(*[x for x,o in zip(g,ok) if o]); R["src"]=np.where(R.file.str.startswith("cs_"),"cody","zip"); H=json.load(open("games.json")); oth=[next(q for q in H[f]["ports"] if q!=i) for f,i in zip(R.file,R.i)]
    d=[person(f,i,w,o) for f,i,w,o in zip(R.file,R.i,R.who,R.own)]; a=[person(f,j,o,w) if o else (None,)*4 for f,j,w,o in zip(R.file,oth,R.who,R.own)]; R["pl"]=[x[0] for x in d]; R["dname"]=[x[0] if "|" not in x[0] else None for x in d]; R["delo"]=[x[1] for x in d]; R["stage"]=[x[2] for x in d]; R["set"]=[x[3] for x in d]; R["aname"]=[x[0] if x[0] and "|" not in x[0] else None for x in a]; R["aelo"]=[x[1] for x in a]
    R["post"]=[post(r) for r in R.itertuples()]; o,first,gap=outcomes(R); o=np.array(o); assert not (o==0).any(),int((o==0).sum()); R["out"]=o; R["first"]=first; R["gap"]=gap; R["k"]=[95+.1*(1 if i==1 else 0) if a==95 else a for a,i in zip(R.kind,R.ist)]; assert not set(R.k)-set(KN),set(R.k)-set(KN)
    np.save("rows.npy",np.flatnonzero(ok)); R.to_pickle("all2.pkl"); np.save("all.npy",V[:,ok]); print(len(R),"moments",round(R.p.sum()),"attempts"); print(R.groupby(["src"]).agg(n=("p","size"),p=("p","sum"),games=("file","nunique")).round().to_string()); q=R[R.pl=="Cody Schwab"]; print("Cody Schwab",len(q),round(q.p.sum()),q.groupby("who").p.sum().round().sort_values(ascending=False).to_dict()); print(R.assign(n=R.k.map(KN)).groupby("n").p.agg(["size","sum"]).round().sort_values("sum",ascending=False).T.to_dict()); sys.exit()
D=A[0]; R=pd.read_pickle("all2.pkl"); V=np.load("all.npy"); kinds=json.load(open("rk_kinds.json")); assert not set(R.k)-set(kinds),set(R.k)-set(kinds)
code=lambda a:np.where(np.isfinite(a),np.clip(np.round(254*np.sqrt(np.clip(np.nan_to_num(a),0,32)/32)),0,254),255).astype("u1"); pk=lambda a:base64.b64encode(zlib.compress(np.ascontiguousarray(a).tobytes(),9)).decode()
a=adtmix(R); V5=np.stack([V[:,:,0],V[:,:,1],V[:,:,T.index("adt49")],V[:,:,T.index("adt94")],V[:,:,2:]@a],2)
# which of the 25 press frames work, and when the projectile comes
d=np.arange(A0,B0+1); R["hit"]=[next((float(d[i]) for i,c in enumerate(x[0]) if c=="h"),np.nan) for x in R.ex]; R["ref"]=R.hit.fillna(R.u.astype(float)+(R.hit-R.u.astype(float)).groupby(R.grp).transform("median")); q=np.array([[[c for c in s] for s in x] for x in R.ex]); P=q=="P"; when=(P*(1<<np.arange(25,dtype="u4"))[None,None]).sum(2).astype("u4"); same=P[:,0,-A0]+2*P[:,2,-A0]; cody=(R.pl=="Cody Schwab").to_numpy(); SP={}
for gr in ("falco","slow"):
    SP[gr]={}
    for n,x in (("Cody Schwab",cody),("everyone else",~cody)):
        b=x&(R.grp==gr).to_numpy()&np.isfinite(R.ref.to_numpy())&(R.p>0).to_numpy(); mu,s=fit(R,b); SP[gr][n]=[round(mu,2),round(s,2)]; w=R.p[b]; G=grids(R,b); print("spread",gr,n,round(w.sum()),SP[gr][n],"| on the real frame",[round(100*np.average(P[b][:,t,-A0],weights=w),1) for t in range(4)],"| from the curve",np.round(100*np.array(chance(G,mu,s,True)),1).tolist())
band=lambda e:np.select([e.isna()]+[e>=t for t in (2700,2500,2200,2000,1800)],[0,2700,2500,2200,2000,1800],1)
mix=lambda c,s:np.random.default_rng(s).permutation(c.max()+1)[c]; f=mix(R.file.astype("category").cat.codes.to_numpy(),5); pl=mix(R.pl.astype("category").cat.codes.to_numpy(),11); o=R.out.to_numpy()+32*(R["first"]=="Z").to_numpy()
assert (R.hp<=60).all() and pl.max()<65536 and f.max()<65536
sit=dict(kind=([kinds.index(x) for x in R.k],"u1"),who=([C.index(w) for w in R.who],"u1"),post=([PO.index(p) for p in R.post],"u1"),hp=(np.round(R.hp*4),"u1"),src=(np.where(R.src=="cody",0,1),"u1"),de=(band(R.delo.astype(float)),"<u2"),ae=(band(R.aelo.astype(float)),"<u2"),stage=(R.stage.astype(float).fillna(0),"<u2"),player=(cody,"u1"),file=(f,"<u2"),p=(np.round(R.p*200),"u1"),out=(o,"u1"),pl=(pl,"<u2"),same=(same,"u1"),at=(np.clip(np.round(R.ref.fillna(0)*4)+40,0,255),"u1"),ht=(np.where((R.kind==55)&(R.y>=4.47)&(R.y<=20.78),1+(R.y.to_numpy()[:,None]>np.array([7.5,9.7,14.5,18])).sum(1),0),"u1"))
sit["old"]=(np.round(R.p*200)>=1,"u1"); np.savez("timing.npz",pl=pl,at=sit["at"][0]); O=dict(wide=["de","ae","stage","file","pl"],chars=C,posts=PO,kinds=[KN[x] for x in kinds],n=len(R),V=pk(code(V5)),when=pk(when.astype("<u4").view("u1").reshape(-1,4).T),spread=SP,sit={n:pk(np.asarray(v).astype(t)) for n,(v,t) in sit.items()})
DIR=os.environ.get("PAGEDIR",D+"/window-explorer"); open(DIR+"/match-data.js","w",encoding="utf-8").write("window.DATA="+json.dumps(O)+";\n"); print(len(R),"moments",round(os.path.getsize(DIR+"/match-data.js")/1e6,2),"MB")
if os.path.isdir("health"):
    H=np.stack([np.load(f"health/{c}.npy") for c in C]); assert H.shape==(25,len(R),12,19),H.shape; h=np.nan_to_num(H.astype("f4"),nan=np.nan); h5=np.stack([h[...,0],h[...,1],h[...,T.index("adt49")],h[...,T.index("adt94")],h[...,2:]@a.astype("f4")],2); bad=~np.isfinite(h5); print("health without an answer",int(bad[:,:,0,0].sum())); x=np.where(bad,255,np.round(np.nan_to_num(h5)*4)).astype("i2"); y=x.copy(); y[...,1:]-=x[...,:-1]; b=pk((y&255).astype("u1").transpose(3,2,1,0)); open(DIR+"/match-health.js","w",encoding="utf-8").write('window.HEALTH="'+b+'";\n'); print("health file",round(len(b)/1e6,2),"MB")
if not os.environ.get("PAGEDIR"):
    OUT=D+"/data/sweep"; zz=(R.out&16)>0
    pd.DataFrame(dict(kind=R.kind,ist=R.ist,src=R.src,file=R.file,n=R.n,port=R.i+1,defender_character=R.who,attacker_character=R.own,action_state=R.s,action_frame=R.fr,face=R.face,speed_share=R.w,stick_x=R.sx,shield_health=R.hp,press=R.press,trigger=R.v,height=R.y,defender=R.dname,defender_elo=R.delo,attacker=R.aname,attacker_elo=R.aelo,major_top_n=R.stage,lucky_stats_set=R.set,attempt_likelihood=R.p,posture=R.post,technique=[NAME[x&7] for x in R.out],it_worked=np.where(R.out&8,"yes","no"),zps_would_have_worked=np.where(zz,"yes","no"),failed_zps_first_button=R["first"],failed_zps_frames_apart=[x if x else "" for x in R.gap])).to_csv(OUT+"/real_situations.csv",index=False,encoding="utf-8-sig")
    np.savez_compressed(OUT+"/real_situations_windows.npz",frames=V.astype("f2"),characters=C,techniques=T); L=pd.read_pickle("likely.pkl"); L.drop(columns=[c for c in ("pre","prev","pn") if c in L]).to_pickle(OUT+"/work/named_likely.pkl"); print("tables written",round(os.path.getsize(OUT+"/real_situations_windows.npz")/1e6,1),"MB")

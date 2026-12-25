# everything the two pages need (index.html = simulation only, matches.html = real replays), packed small: windows are stored as one byte each, frames = 32*(code/254)^2, 255 = no data
import os; HOME=os.environ.get("PS_HOME",".")
from weigh import *
import zlib,base64,os
D=os.path.join(HOME,r"."); R=pd.read_pickle("all2.pkl").reset_index(drop=True); V=np.load("all.npy"); z=np.load("page.npz")
code=lambda a:np.where(np.isfinite(a),np.clip(np.round(254*np.sqrt(np.clip(np.nan_to_num(a),0,32)/32)),0,254),255).astype("u1")
pk=lambda a:base64.b64encode(zlib.compress(np.ascontiguousarray(a).tobytes(),9)).decode()
KN={55:"Falco's laser",54:"Fox's laser",49:"Dr. Mario's pill",95.0:"Samus's homing missile",95.1:"Samus's super missile",94:"Samus's Charge Shot",99:"Peach's turnip",58:"Link's bomb",59:"Young Link's bomb",60:"Link's boomerang",61:"Young Link's boomerang",64:"Link's arrow",65:"Young Link's arrow",106:"Ice Climbers' ice block",107:"Ice Climbers' Blizzard",86:"Yoshi's egg",48:"Mario's fireball",105:"Luigi's fireball",89:"Pikachu's Thunder Jolt",91:"Pichu's Thunder Jolt",50:"Kirby's cutter",66:"Ness's PK Fire",122:"Game & Watch's sausage",93:"Samus's bomb"}
k=[95+.1*(1 if i==1 else 0) if a==95 else a for a,i in zip(R.kind,R.ist)]; R["k"]=k; kinds=[q for q in KN if (R.k==q).any()]; print([(KN[q],int((R.k==q).sum())) for q in kinds]); print("not named",set(R.k)-set(KN))
PO="stand_front stand_back crouch_front crouch_back crouch_down stand_up walk_slow_to walk_mid_to walk_fast_to walk_slow_away walk_mid_away walk_fast_away turn_to_face turn_away landing_front landing_back dash_to dash_away run_to run_away teeter_front teeter_back".split()
a=adtmix(R); V5=np.stack([V[:,:,0],V[:,:,1],V[:,:,T.index("adt49")],V[:,:,T.index("adt94")],V[:,:,2:]@a],2); print("adt values used",{v:round(float(s),3) for v,s in zip(ADT,a)})
pl={"Cody Schwab":1,"Zain":2,"Hungrybox":3}; main={1:"fox",2:"marth",3:"jigglypuff"}
who=[pl.get(d,0) if main.get(pl.get(d,0))==w else 0 for d,w in zip(R.dname,R.who)]; att=[pl.get(d,0) for d in R.aname]
g=R.file.astype("category").cat.codes.to_numpy(); f=np.random.default_rng(5).permutation(g.max()+1)[g]; typ=np.where(R.src=="own",0,np.where(R.set.isna(),1,2))
band=lambda e:np.select([e.isna()]+[e>=t for t in (2700,2500,2200,2000,1800)],[0,2700,2500,2200,2000,1800],1) # the page only needs the cutoffs, not anybody's rating
# what really happened, and whether ZPS on the same frame would have reflected it
from outcome import outcomes
out=outcomes(R)
sit=dict(kind=(np.array([kinds.index(q) for q in R.k]),"u1"),who=(np.array([C.index(w) for w in R.who]),"u1"),post=(np.array([PO.index(p) for p in R.post]),"u1"),hp=(np.round(R.hp*4),"u1"),src=(typ,"u1"),de=(band(R.delo),"<u2"),ae=(band(R.aelo),"<u2"),stage=(R.stage.fillna(0),"<u2"),player=(np.array(who),"u1"),file=(f,"<u2"),p=(np.round(R.p*200),"u1"),old=(R.old.astype(int),"u1"),out=(out,"u1"))
print("players",{n:int((np.array(who)==i).sum()) for n,i in pl.items()},"own/net/tournament",np.bincount(typ))
o=dict(chars=C,posts=PO,kinds=[KN[q] for q in kinds],n=len(R),V=pk(code(V5)),sit={n:pk(np.asarray(v).astype(t)) for n,(v,t) in sit.items()})
# simulation only: every laser height counts the same. stick = dashes and runs with the stick not pushed all the way, at 60, 50, 40, 30 and 20 shield health
F=np.load(D+r"\data\sweep\falco_tables.npz"); wy=[str(x) for x in F["ways"]]; stick=np.stack([F["partial_stick"][...,[wy.index(f"{t}|{h}") for t in ("digital","zps","adt49","adt94")]].astype("f8").mean(2) for h in (60,50,40,30,20)],2)
SIM=dict(chars=C,posts=PO,h1=pk(code(z["h1"])),t1=pk(code(z["t1"])),stick=pk(code(stick)))
# by the height it hits at
Q=json.load(open("slide.json")); ks=[95+.1*(1 if q["ist"]==1 else 0) if q["kind"]==95 else q["kind"] for q in Q]; SK=[q for q in KN if q in ks or q in(54,55)]; SP=["stand_front","crouch_front","dash_to","dash_away","run_to","run_away"]; NB=12
B=np.full((len(SK),6,25,5,4,NB),np.nan); miss=0; rowsv=0
for ci,c in enumerate(C):
    for q,l in ((55,"falco"),(54,"fox")):
        for hi,e in enumerate(("",".50",".40",".30",".20")):
            h=np.load(f"hts/{c}.{l}{e}.npy")
            for b in range(NB): B[SK.index(q),:,ci,hi,:,b]=h[:,b*4:b*4+4,:].mean(1)
    for pi,p in enumerate(SP):
        fn=f"sld/{c}.{p}.npy"
        if not os.path.exists(fn): miss+=1; continue
        m=np.load(fn); kk=np.array(ks)[m[:,0].astype(int)]; b=np.floor(m[:,1]/2).astype(int); w=m[:,4]; rowsv+=len(m)
        for q in SK:
            if q in (54,55): continue
            for h in range(NB):
                s=(kk==q)&(b==h)
                if w[s].sum()<1: continue
                x=np.average(m[s,5:],axis=0,weights=w[s]).reshape(4,6)[:,:5]; B[SK.index(q),pi,ci,:,:,h]=x.T
SIM.update(hk=[KN[q] for q in SK],hposts=SP,B=pk(code(B))); np.savez_compressed(D+r"\data\sweep\projectiles_by_height.npz",frames=B.astype("f2"),projectiles=[KN[q] for q in SK],postures=SP,characters=C,shield_health=[60,50,40,30,20],techniques=["digital","zps","adt49","adt94"],height_from=np.arange(NB)*2)
for nm,x in (("sim-data.js",SIM),("match-data.js",o)): open(D+"\\window-explorer\\"+nm,"w",encoding="utf-8").write("window.DATA="+json.dumps(x)+";\n"); print(nm,round(os.path.getsize(D+"\\window-explorer\\"+nm)/1e6,2),"MB")
print("missing slides",miss,"rows",rowsv); np.save("B.npy",B)

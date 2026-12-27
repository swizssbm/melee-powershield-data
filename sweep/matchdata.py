# window-explorer/match-data.js: every simulated moment from real matches, packed small. Windows are one byte each, frames = 32*(code/254)^2, 255 = no data. usage: matchdata.py <project folder>
import sys,zlib,base64,os; D=sys.argv[1]; sys.argv=sys.argv[:1]
from weigh import *
from outcome import outcomes
R=pd.read_pickle("all2.pkl").reset_index(drop=True); V=np.load("all.npy")
code=lambda a:np.where(np.isfinite(a),np.clip(np.round(254*np.sqrt(np.clip(np.nan_to_num(a),0,32)/32)),0,254),255).astype("u1")
pk=lambda a:base64.b64encode(zlib.compress(np.ascontiguousarray(a).tobytes(),9)).decode()
KN={55:"Falco's laser",54:"Fox's laser",49:"Dr. Mario's pill",95.0:"Samus's homing missile",95.1:"Samus's super missile",94:"Samus's Charge Shot",99:"Peach's turnip",58:"Link's bomb",59:"Young Link's bomb",60:"Link's boomerang",61:"Young Link's boomerang",64:"Link's arrow",65:"Young Link's arrow",106:"Ice Climbers' ice block",107:"Ice Climbers' Blizzard",86:"Yoshi's egg",48:"Mario's fireball",105:"Luigi's fireball",89:"Pikachu's Thunder Jolt",91:"Pichu's Thunder Jolt",50:"Kirby's cutter",66:"Ness's PK Fire",122:"Game & Watch's sausage",93:"Samus's bomb"}
PO="stand_front stand_back crouch_front crouch_back crouch_down stand_up walk_slow_to walk_mid_to walk_fast_to walk_slow_away walk_mid_away walk_fast_away turn_to_face turn_away landing_front landing_back dash_to dash_away run_to run_away teeter_front teeter_back".split()
R["k"]=[95+.1*(1 if i==1 else 0) if a==95 else a for a,i in zip(R.kind,R.ist)]; kinds=[q for q in KN if (R.k==q).any()]; assert not set(R.k)-set(KN)
a=adtmix(R); V5=np.stack([V[:,:,0],V[:,:,1],V[:,:,T.index("adt49")],V[:,:,T.index("adt94")],V[:,:,2:]@a],2)
pl={"Cody Schwab":1,"Zain":2,"Hungrybox":3}; main={1:"fox",2:"marth",3:"jigglypuff"}; who=[pl.get(d,0) if main.get(pl.get(d,0))==w else 0 for d,w in zip(R.dname,R.who)]
c=R.file.astype("category").cat.codes.to_numpy(); f=np.random.default_rng(5).permutation(c.max()+1)[c]; typ=np.where(R.src=="own",0,np.where(R.set.isna(),1,2))
band=lambda e:np.select([e.isna()]+[e>=t for t in (2700,2500,2200,2000,1800)],[0,2700,2500,2200,2000,1800],1) # the page only needs the cutoffs, not anybody's rating
o,first,gap=outcomes(R) # what was pressed and whether it worked: see outcome.py. +32 = a failed ZPS with Z first
o=o+32*(np.array(first)=="Z")
sit=dict(kind=(np.array([kinds.index(q) for q in R.k]),"u1"),who=(np.array([C.index(w) for w in R.who]),"u1"),post=(np.array([PO.index(p) for p in R.post]),"u1"),hp=(np.round(R.hp*4),"u1"),src=(typ,"u1"),de=(band(R.delo),"<u2"),ae=(band(R.aelo),"<u2"),stage=(R.stage.fillna(0),"<u2"),player=(np.array(who),"u1"),file=(f,"<u2"),p=(np.round(R.p*200),"u1"),old=(R.old.astype(int),"u1"),out=(o,"u1"))
O=dict(chars=C,posts=PO,kinds=[KN[q] for q in kinds],n=len(R),V=pk(code(V5)),sit={n:pk(np.asarray(v).astype(t)) for n,(v,t) in sit.items()})
open(D+"/window-explorer/match-data.js","w",encoding="utf-8").write("window.DATA="+json.dumps(O)+";\n"); print(len(R),"moments",round(os.path.getsize(D+"/window-explorer/match-data.js")/1e6,2),"MB",[(KN[q],int((R.k==q).sum()),round(R.p[R.k==q].sum())) for q in kinds])

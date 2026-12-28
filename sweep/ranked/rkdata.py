# the ranked moments for the real replays page and the tables: window-explorer/ranked-falco.js (Master defenders), ranked-falco-diamond.js, ranked-falco-platinum.js and ranked-rest.js, the same four as ranked-mixed-... for matches between two different ranks, data/sweep/ranked_situations.csv.gz and ranked_windows.npz.
# usage: rkdata.py <melee-ps folder>. Needs moments.pkl, likely.pkl (ranked presses with their likelihood), rkreal/ and rkhealth/
import sys,zlib,base64,os,json,glob,time; D=sys.argv[1]; sys.argv=["x","11597"]
import numpy as np,pandas as pd
from weigh import C,T,ADT,adtmix
from outcome import outcomes,NAME
from timing import grids,fit,chance,A0,B0
t0=time.time(); m=pd.read_pickle("moments.pkl").reset_index(drop=True); fr=json.load(open("rkq_from.json"))+[len(m)]; K=int(os.environ.get("SETS",len(fr)-1)); m=m[:fr[K]]; # SETS = only the first few, for a try
V=np.stack([np.concatenate([np.load(f"rkreal/{k}_{c}.npy") for k in range(K)]) for c in C]); assert V.shape[:2]==(25,len(m)),V.shape
L=pd.read_pickle("likely.pkl"); k={(f,i,n):x for f,i,n,x in zip(L.f,L.i,L.n,zip(L.p,L.u,L.grp,L.zt))}; g=[k.get(x) for x in zip(m.file,m.i,m.n)]; have=np.array([x is not None for x in g])&~m.kind.isin([88]).to_numpy(); # 88 = Pikachu's Thunder, which is not simulated
ok=have&np.isfinite(V[:,:,0]).all(0); print("moments",len(m),"| not among the scored presses",int((~have).sum()),"| no answer",int((have&~ok).sum()),"| scored attempts",round(L.p.sum()),"in moments",round(sum(x[0] for x,o in zip(g,ok) if o)))
R=m[ok].reset_index(drop=True); V=V[:,ok]; keep=np.flatnonzero(ok); R["p"],R["u"],R["grp"],R["zt"]=zip(*[x for x,o in zip(g,ok) if o])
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
R["post"]=[post(r) for r in R.itertuples()]; o,first,gap=outcomes(R); o=np.array(o); assert not (o==0).any(),int((o==0).sum())
d=np.arange(A0,B0+1); R["hit"]=[next((float(d[i]) for i,c in enumerate(x[0]) if c=="h"),np.nan) for x in R.ex]; R["ref"]=R.hit.fillna(R.u.astype(float)+(R.hit-R.u.astype(float)).groupby(R.grp).transform("median")); q=np.array([[[c for c in s] for s in x] for x in R.ex]); P=q=="P"; when=(P*(1<<np.arange(25,dtype="u4"))[None,None]).sum(2).astype("u4"); same=P[:,0,-A0]+2*P[:,2,-A0]
S={}
for gr in ("falco","slow"):
    a=(R.grp==gr).to_numpy()&np.isfinite(R.ref.to_numpy())&(R.p>0).to_numpy(); mu,s=fit(R,a); S[gr]=[round(mu,2),round(s,2)]; w=R.p[a]; print("spread",gr,round(w.sum()),S[gr],"| on the real frame",[round(100*np.average(P[a][:,t,-A0],weights=w),1) for t in range(4)],"| from the curve",np.round(100*np.array(chance(grids(R,a),mu,s,True)),1).tolist())
json.dump(S,open("rk_spread.json","w"))
# ---------- the page's file
# half the steps of match-data.js: a typical window is 0.03 frames off, averages less than 0.001
code=lambda a:np.where(np.isfinite(a),np.clip(np.round(127*np.sqrt(np.clip(np.nan_to_num(a),0,32)/32)),0,127),255).astype("u1"); pk=lambda a:base64.b64encode(zlib.compress(np.ascontiguousarray(a).tobytes(),9)).decode()
import re; KN=eval(re.search(r"KN=(\{.*?\})\n",open("matchdata.py",encoding="utf-8").read())[1]); PO=re.search(r'PO="(.*?)"',open("matchdata.py",encoding="utf-8").read())[1].split(); old=pd.read_pickle("../idea/all2.pkl")
kk=lambda R:pd.Series([95+.1*(1 if i==1 else 0) if a==95 else a for a,i in zip(R.kind,R.ist)]); R["k"]=kk(R); kinds=[x for x in KN if (R.k==x).any() or (kk(old)==x).any()]; assert not set(R.k)-set(KN),set(R.k)-set(KN)
json.dump(kinds,open("rk_kinds.json","w")) # matchdata.py uses the same list, so a number means the same projectile in both files
a=adtmix(R); print("ADT values pressed",dict(zip(ADT,a.round(3)))); V5=np.stack([V[:,:,0],V[:,:,1],V[:,:,T.index("adt49")],V[:,:,T.index("adt94")],V[:,:,2:]@a],2); RK={"Platinum":1,"Diamond":2,"Master":3,"":0}
c=R.file.astype("category").cat.codes.to_numpy(); f=np.random.default_rng(6).permutation(c.max()+1)[c]
ports=R.groupby("file").i.transform("min"); PF=tuple("ranked-"+m+f+".js" for m in ("","mixed-") for f in ("falco","falco-diamond","falco-platinum","rest")); mix=(R["rank"]!=R.arank).to_numpy(); pf=np.where(R.kind==55,3-np.array([RK[x] for x in R["rank"]]),3)+4*mix; so=(lambda o:o[np.round(R.p.to_numpy()[o]*200)>=1])(np.lexsort((R.hp,R.y,[C.index(w) for w in R.who],[PO.index(p) for p in R.post],[kinds.index(x) for x in R.k],pf))) # similar moments next to each other pack smaller. Presses whose likelihood rounds to 0 weigh nothing and stay out of the page's file
bits=np.array([RK[x] for x in R["rank"]])+4*np.array([RK[x] for x in R.arank])+16*(R.i!=ports).astype(int).to_numpy()
out=o+32*(np.array(first)=="Z"); ht=np.where((R.kind==55)&(R.y>=4.47)&(R.y<=20.78),1+(R.y.to_numpy()[:,None]>np.array([7.5,9.7,14.5,18])).sum(1),0); lay=lambda v,t:np.asarray(v)[so].astype(t)
sit=dict(kind=lay([kinds.index(x) for x in R.k],"u1"),who=lay([C.index(w) for w in R.who],"u1"),post=lay([PO.index(p) for p in R.post],"u1"),hp=lay(np.round(R.hp*4),"u1"),file=lay(f&65535,"<u2"),fh=lay(f>>16,"u1"),p=lay(np.round(R.p*200),"u1"),old=lay(np.ones(len(R)),"u1"),out=lay(out,"u1"),same=lay(same,"u1"),at=lay(np.clip(np.round(R.ref.fillna(0)*4)+40,0,255),"u1"),ht=lay(ht,"u1"),dr=lay(bits,"u1"))
DIR=os.environ.get("PAGEDIR",D+"/window-explorer"); fa=pf[so]; assert (np.diff(fa)>=0).all() and set(pf)<=set(range(8)); w4=when[so].astype("<u4"); V8=code(V5)[:,so]
for x,nm in enumerate(PF): # Falco's lasers by the defender's rank and a file for the rest, matches between different ranks apart, so that none gets too big for GitHub's web page
    a=fa==x; b=pk(V8[:,a].transpose(2,0,1)); O=dict(ranked=1,half=1,spread=S,n=int(a.sum()),all=int((pf==x).sum()),wide=["file"],V=b,when=pk(np.ascontiguousarray(w4[a]).view("u1").reshape(-1,4).T),sit={k:pk(v[a]) for k,v in sit.items()}); W=DIR+"/"+nm; open(W,"w",encoding="utf-8").write('(window.RANKED=window.RANKED||{})["'+nm+'"]='+json.dumps(O)+";\n"); print(nm,O["all"],"moments,",O["n"],"in the file,",round(os.path.getsize(W)/1e6,2),"MB",round(time.time()-t0),"s")
np.savez("rk_rows.npz",keep=keep,so=so); z=pd.Series([x&7 for x in o]); print("pressed",{NAME[x]:int(n) for x,n in z.value_counts().items()},"attempts",{NAME[x]:round(R.p[z==x].sum()) for x in set(z)}); print(R.assign(n=[KN[x] for x in R.k]).groupby("n").p.agg(["size","sum"]).round().sort_values("sum",ascending=False).to_string())
# ---------- tables
R["technique"]=[NAME[x&7] for x in o]; R["it_worked"]=np.where(o&8,"yes","no"); R["zps_would_have_worked"]=np.where(o&16,"yes","no"); R["failed_zps_first_button"]=first; R["failed_zps_frames_apart"]=[x if x else "" for x in gap]; R.to_pickle("rk_final.pkl"); np.save("rk_final.npy",V)
OUT=D+"/data/sweep"
if not os.environ.get("PAGEDIR"):
    # which = a number in random order instead of the replay's name, the same one as on the page. Names and codes are not in the collection at all
    pd.DataFrame(dict(match=f,port=np.where(R.i!=ports,2,1),defender_rank=R["rank"],attacker_rank=R.arank,defender_character=R.who,attacker_character=R.own,projectile=[KN[x] for x in R.k],projectile_id=R.kind,projectile_height=R.y.round(3),stance=R.post,action_state=R.s,action_frame=R.fr,shield_health=R.hp.round(2),technique=R.technique,analog_value=pd.Series(R.v).where(R.press.isin(["adt","late"])).astype("Int64"),attempt_likelihood=R.p.round(3),it_worked=R.it_worked,zps_would_have_worked=R.zps_would_have_worked,failed_zps_first_button=R.failed_zps_first_button,failed_zps_frames_apart=R.failed_zps_frames_apart)).to_csv(OUT+"/ranked_situations.csv.gz",index=False,encoding="utf-8-sig"); NW=["ranked_windows.npz"]+[f"ranked_windows_{k}.npz" for k in range(2,-(-len(R)//80000)+1)]; [os.remove(x) for x in glob.glob(OUT+"/ranked_windows*.npz")]; cut=np.linspace(0,len(R),len(NW)+1).round().astype(int)
    for x,nm in enumerate(NW): u=V5[:,cut[x]:cut[x+1]]; np.savez_compressed(OUT+"/"+nm,codes=np.where(np.isfinite(u),np.round(254*np.sqrt(np.clip(np.nan_to_num(u),0,32)/32)),255).astype("u1"),first_row=int(cut[x]),characters=C,techniques=["digital","zps","adt49","adt94","adt_as_pressed"],note="working frames = 32*(code/254)**2, 255 = no answer. first_row = the row of ranked_situations.csv.gz this file starts at, counted from 0")
    np.savez_compressed(OUT+"/work/ranked_all_techniques.npz",frames=np.round(V*32).astype("u2"),characters=C,techniques=T,note="frames x 32"); print([(x,round(os.path.getsize(OUT+"/"+x)/1e6,1)) for x in ["ranked_situations.csv.gz"]+NW])

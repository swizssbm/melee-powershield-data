# puts the attempt likelihoods, the techniques and the outcomes on the simulated moments, and writes the tables the page, the charts and the public copy use.
# Running it again is safe: it only drops four-player games and fills everything in anew.
# usage: attempts.py <data/sweep folder>. Reads all2.pkl and all.npy (from everything.py and pack.py) and likely.pkl (likely.py)
import sys,os; OUT=sys.argv[1]; sys.argv=sys.argv[:1]
from weigh import *
from outcome import outcomes,NAME
R=pd.read_pickle("all2.pkl").reset_index(drop=True); V=np.load("all.npy"); Z=__import__("zlist").ZL(); nm={os.path.basename(z[0])+"|"+z[1]:f"z{i:05d}.slp" for i,z in enumerate(Z)}; back={v:k for k,v in nm.items()}
TM=pd.read_pickle("teams.pkl"); one=np.array([TM.get(back.get(f,f),(0,2))==(0,2) for f in R.file]); print("singles",one.sum(),"of",len(R)); R=R[one].reset_index(drop=True); V=V[:,one]
q=pd.read_pickle("likely.pkl"); K={(nm.get(f,f),n):p for f,n,p in zip(q.f,q.n,q.p)}; old=R.p.sum(); R["p"]=[K.get(k,0.) for k in zip(R.file,R.n)]; print("attempts",round(old),"->",round(R.p.sum()),"| no longer in the press list",sum(k not in K for k in zip(R.file,R.n)))
o,first,gap=outcomes(R); R.to_pickle("all2.pkl"); np.save("all.npy",V); T0=R.copy()
T0["technique"]=[NAME[x&7] for x in o]; T0["it_worked"]=np.where(o==0,"",np.where(o&8,"yes","no")); T0["zps_would_have_worked"]=np.where(o==0,"",np.where(o&16,"yes","no")); T0["failed_zps_first_button"]=first; T0["failed_zps_frames_apart"]=[g if g else "" for g in gap]
T0.drop(columns=["set_"]).rename(columns=dict(who="defender_character",p="attempt_likelihood",old="counted_by_the_old_rule",own="attacker_character",dname="defender",delo="defender_elo",aname="attacker",aelo="attacker_elo",stage="major_top_n",set="lucky_stats_set",s="action_state",fr="action_frame",w="speed_share",sx="stick_x",hp="shield_health",v="trigger",y="height",post="posture")).to_csv(OUT+"/real_situations.csv",index=False,encoding="utf-8-sig")
np.savez_compressed(OUT+"/real_situations_windows.npz",frames=V.astype("f2"),characters=C,techniques=T)
# every press near a projectile, with what the model saw
kind=np.where(q.zt&(q.press!="zps"),"failed_zps",q.press.replace({"held":"digital"})); pd.DataFrame(dict(source=q.src,replay=q.f,frame_index=q.n,player=q.who,projectile_id=q.kind,press=kind,shield_health=q.hp,action_state=q.s0,frames_early=q.t.round(2),frames_before_shield_edge=np.where(q.grp=="slow",q.u.round(2),np.nan),what_happened=q.how,frames_since_jump=q.jage,laser_frames_after_jump=np.where(q.sh,q.jdel,np.nan),usual_laser_frames_after_jump=q.use,attempt_likelihood=q.p.round(3))).to_csv(OUT+"/press_likelihoods.csv",index=False,encoding="utf-8-sig")
print(T0.assign(g=np.where(R.kind==55,"Falco",np.where(R.kind==54,"Fox","other")),ok=o&8>0,z=o&16>0).groupby(["g","src","technique"]).apply(lambda x:pd.Series(dict(presses=len(x),attempts=round(x.attempt_likelihood.sum()) if "attempt_likelihood" in x else round(x.p.sum()),worked=round(100*np.average(x.ok,weights=x.p+1e-9)),zps_saves=round(100*np.average(x.z,weights=(x.p*~x.ok)+1e-9)))),include_groups=False).to_string())

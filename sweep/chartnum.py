# the simulation charts' numbers against Falco's lasers: every character, stance and laser height counts the same
import os; HOME=os.environ.get("PS_HOME",".")
import numpy as np,json
z=np.load("page.npz"); h=z["h1"].astype(float); t=z["t1"].astype(float); D=os.path.join(HOME,r".")
F=np.load(D+r"\data\sweep\falco_tables.npz"); wy=[str(x) for x in F["ways"]]; st=F["partial_stick"][...,[wy.index(f"{q}|60") for q in ("digital","zps","adt49","adt94")]].astype("f8").mean(2)
PN=["Standing, facing it","Standing, facing away","Crouching, facing it","Crouching, facing away","Going into crouch","Standing up from crouch","Slow walk toward it","Medium walk toward it","Fast walk toward it","Slow walk away","Medium walk away","Fast walk away","Turning to face it","Turning away","Landing, facing it","Landing, facing away","Dash toward it","Dash away","Run toward it","Run away","Teetering, facing it","Teetering, facing away"]
SIX=[0,2,16,17,18,19]; f=h[:,:,:,59].mean(0); row=lambda p:[PN[p],"",f[p].tolist()]; g=lambda n:[n,None,None]
IDX={80:0,85:1,90:2,95:3}; IDR={65:0,75:1,85:2,95:3}; stk=lambda a,w,l:[[f"{w}, stick at {x}%","",st[:,a+(IDX if "Dash" in w else IDR)[x]].mean(0).tolist()] for x in l[::-1]]
post=[g("Standing and crouching")]+[row(p) for p in range(6)]+[g("Walking and turning")]+[row(p) for p in range(6,14)]+[g("Landing and ledge")]+[row(p) for p in (14,15,20,21)]+[g("Dashing"),row(16)]+stk(0,"Dash toward",[80,95])+[row(17)]+stk(4,"Dash away",[80,95])+[g("Running"),row(18)]+stk(8,"Run toward",[65,95])+[row(19)]+stk(12,"Run away",[65,95])
json.dump(dict(hp=h[:,SIX].mean((0,1)).tolist(),adt=t[:,SIX].mean((0,1)).T[::-1].tolist(),post=post,chars=h[:,SIX,:,59].mean(1).tolist(),postures=h[:,:,:,59].tolist()),open(D+r"\data\sweep\falco_equal_weight.json","w"))

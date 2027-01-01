"""window-explorer/arrivals.js: when the projectile of every press on the real replays page reached the shield or body, in whole frames after the press (0 = on the press frame). One byte each, in the order of the page's files.
Run it again after matchdata.py or ranked/rkdata.py. usage: arrivals.py <melee-ps folder> <all2.pkl> <folder with rk_final.pkl and rk_rows.npz>"""
import sys,os,re,json,zlib,base64; import numpy as np,pandas as pd
D,OLD,RK=sys.argv[1:4]; W=D+"/window-explorer/"; un=lambda s,t="u1":np.frombuffer(zlib.decompress(base64.b64decode(s)),t)
R=pd.read_pickle(OLD).reset_index(drop=True); F=pd.read_pickle(RK+"/rk_final.pkl"); so=np.load(RK+"/rk_rows.npz")["so"]; cat=lambda f:np.concatenate([f(R),f(F)[so]]); J=cat(lambda R:R.j.to_numpy()).astype("u1"); HP=cat(lambda R:np.round(R.hp.to_numpy()*4)).astype("u1"); KD=cat(lambda R:R.kind.to_numpy())==55
# the page's own files say how healthy each shield was and which are Falco's lasers, so they show whether everything is in the same order
load=lambda f:json.loads(re.sub(r'^[^=]*=(?=\{)|^.*?\]=(?=\{)',"",open(W+f,encoding="utf-8").read().strip().rstrip(";"),count=1)); q=[load(f) for f in ["match-data.js"]+[m+f+".js" for m in ("ranked-","ranked-mixed-") for f in ("falco","falco-diamond","falco-platinum","rest")]]
hp=np.concatenate([un(x["sit"]["hp"]) for x in q]); kd=np.concatenate([un(x["sit"]["kind"]) for x in q])==0; assert len(hp)==len(J) and (hp==HP).all() and (kd==KD).all(),(len(hp),len(J)); assert J.max()<=17
s=base64.b64encode(zlib.compress(J.tobytes(),9)).decode(); open(W+"arrivals.js","w",encoding="utf-8",newline="\n").write("window.ARRIVED="+json.dumps(dict(n=len(J),j=s))+";\n"); print(len(J),"presses,",round(len(s)/1000),"kB, by frame",np.bincount(J).tolist())

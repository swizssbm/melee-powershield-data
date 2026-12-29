import os; HOME=os.environ.get("PS_HOME",".")
"""window-explorer/laser-heights.js: which of Falco's 47 short hop heights every laser press on the real replays page came in at, and what each of those lasers does to each character in each stance.
The page loads it when somebody chooses a laser height for the character (goes overhead, hits but too high for normal, ...). Run it again after matchdata.py or ranked/rkdata.py.
usage: laserheights.py <melee-ps folder> <all2.pkl> <folder with rk_final.pkl and rk_rows.npz>"""
import sys,os,re,json,zlib,base64; import numpy as np,pandas as pd
D,OLD,RK=sys.argv[1:4]; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE+"/near"); os.environ["PS_HOME"]=D; from nearpage import fit
S=D+"/data/sweep/"; W=D+"/window-explorer/"; pk=lambda a:base64.b64encode(zlib.compress(np.ascontiguousarray(a).tobytes(),9)).decode(); un=lambda s,t="u1":np.frombuffer(zlib.decompress(base64.b64decode(s)),t)
Y=np.load(S+"simulation_windows.npz")["falco_heights"]; near=np.load(S+"near_falco_real_heights.npz"); more=np.load(S+"near_falco_more_stances.npz"); PO=re.search(r'PO="(.*?)"',open(HERE+"/matchdata.py",encoding="utf-8").read())[1].split()
G=np.concatenate([fit(near["shares"].astype(float),Y),fit(more["shares"].astype(float),Y)],1); names=[str(x) for x in near["stances"]]+[str(x) for x in more["stances"]]; G=G[:,[names.index(p) for p in PO]]; assert G.shape==(25,len(PO),47)
def index(R): y=R.y.to_numpy(float); o=np.abs(y[:,None]-Y).argmin(1)+1; return np.where((R.kind==55)&(y>=4.47)&(y<=20.78),o,0).astype("u1") # the closest of the 47, 0 = not a short hop laser's height
R=pd.read_pickle(OLD).reset_index(drop=True); F=pd.read_pickle(RK+"/rk_final.pkl"); so=np.load(RK+"/rk_rows.npz")["so"]; H=np.concatenate([index(R),index(F)[so]])
# the page's own files say which height type each press has, so they show whether everything is in the same order
load=lambda f:json.loads(re.sub(r'^[^=]*=(?=\{)|^.*?\]=(?=\{)',"",open(W+f,encoding="utf-8").read().strip().rstrip(";"),count=1)); files=["match-data.js"]+[m+f+".js" for m in ("ranked-","ranked-mixed-") for f in ("falco","falco-diamond","falco-platinum","rest")]; T=[]; K=[]
for f in files: q=load(f); T.append(un(q["sit"]["ht"])); K.append(un(q["sit"]["kind"])); fk=q.get("kinds",None) or fk; assert len(T[-1])==q["n"]
T,K=np.concatenate(T),np.concatenate(K); assert len(T)==len(H),(len(T),len(H)); assert ((T>0)==(H>0)).all(); t=1+(Y[:,None]>np.array([7.5,9.7,14.5,18])).sum(1); d=T[H>0]!=t[H[H>0]-1]; print(len(H),"presses,",int((H>0).sum()),"with a laser height | in another height type than the page says:",int(d.sum())); assert d.mean()<.002
q=dict(n=len(H),n0=len(R),h=pk(H),g=pk(G.transpose(1,2,0))); open(W+"laser-heights.js","w",encoding="utf-8",newline="\n").write("window.LASERS="+json.dumps(q)+";\n"); print(round(os.path.getsize(W+"laser-heights.js")/1000),"kB; heights",round(len(q["h"])/1000),"groups",round(len(q["g"])/1000))

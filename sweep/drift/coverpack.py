# the results of cov.py as one small file for the real replays page. usage: coverpack.py <melee-ps folder> [cov_0.json cov_1.json ...]
# One row per press at a short hop laser that can be moved to other timings. Rows are sorted so that similar ones are neighbours, which makes the file about a quarter smaller. ix = the press's place in real_situations.csv
import sys,json,glob,base64,zlib,numpy as np,pandas as pd
M=sys.argv[1]; F=sys.argv[2:] or sorted(glob.glob("cov_[0-9].json")); O=[r for f in F for r in json.load(open(f))]; D=pd.read_csv(M+"/data/sweep/real_situations.csv",usecols=["attempt_likelihood","action_state","defender_character","kind"],encoding="utf-8-sig"); assert len({r[0] for r in O})==len(O)==(D.kind==55).sum(),(len(O),(D.kind==55).sum())
like=D.attempt_likelihood.to_numpy(); R=[r for r in O if not r[1] and round(200*like[r[0]])>=1]; n=len(R); u=lambda s,t: np.frombuffer(base64.b64decode(s),t)
B=np.array([1,2]+[3]*2+[4]*3+[5]*4+[6]*5+[7]*5+[8]*5+[9]*5+[10]*5+[11]*4+[12]*4+[13]*3+[14]*2); assert len(B)==49
p=np.array([u(r[2],np.uint8) for r in R]).reshape(n,4,4,49).astype(int); m=np.array([u(r[3],np.uint16) for r in R]).reshape(n,4,4,49); h=np.array([u(r[4],np.uint8) for r in R]); X=np.array([[u(x,np.float32) for x in r[5]] for r in R]); ix=np.array([r[0] for r in R])
bad=np.isnan(X); a=np.where(bad,0,np.ceil(-np.nan_to_num(X)/5).astype(int)+B+16); assert a[~bad].min()>0 and a.max()<256; rel=np.where(p>0,p-a[:,:,None,:],0); lo=rel[p>0].min(); q=np.where(p>0,rel-lo+1,0); assert q.max()<256 and not (p>0)[np.broadcast_to(bad[:,:,None,:],p.shape)].any()
v,inv,c=np.unique(m,return_inverse=True,return_counts=True); o=np.argsort(-c,kind="stable"); rank=np.empty(len(v),int); rank[o]=np.arange(len(v)); mi=rank[inv].reshape(m.shape)
ph=np.where(bad[:,0,5],0,np.mod(np.nan_to_num(X[:,0,5]),5)); s=np.lexsort((ph,D.action_state.to_numpy()[ix],D.defender_character.to_numpy()[ix].astype(str))); a,q,mi,h,ix=a[s],q[s],mi[s],h[s],ix[s]; g=[R[i] for i in s]
t=lambda x: np.transpose(x,(1,0,3,2)); far=t(mi).ravel(); e=np.flatnonzero(far>=255); da=np.transpose(a,(1,0,2)).copy(); da[...,1:]-=np.transpose(a,(1,0,2))[...,:-1]
Z={}; pk=lambda k,x: Z.__setitem__(k,base64.b64encode(zlib.compress(np.ascontiguousarray(x).tobytes(),9)).decode())
pk("ix",ix.astype("<u2")); pk("a",(da&255).astype("u1")); pk("q",t(q).astype("u1")); pk("m",np.minimum(far,255).astype("u1")); pk("h",np.packbits(h.astype("u1"),bitorder="little")); pk("p",np.array([min(255,max(0,r[6])) for r in g],"u1")); pk("g",np.array([round(r[7]) for r in g],"<i2")); pk("v",np.array([2 if r[15]>.5 else 0 if r[15]<-.5 else 1 for r in g],"u1")) # Falco at the jump: moving away, in place, toward the defender
out=dict(n=n,lo=int(lo),masks=[int(v[i]) for i in o],far=[[int(i),int(far[i])] for i in e],of=len(O),why={},**Z)
for r in O: out["why"][r[1] or "used"]=out["why"].get(r[1] or "used",0)+1
f=M+"/window-explorer/coverage-data.js"; open(f,"w",encoding="utf-8").write("window.COVER="+json.dumps(out,separators=(",",":"))+";\n"); print(n,"presses",{k:round(len(x)/1e6,2) for k,x in Z.items()},"MB, rare masks",len(e),out["why"])

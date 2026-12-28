# window-explorer/ranked-health.js: the ranked moments of rkhealth.py at 12 shield healths, packed like match-health.js, with the place of each one in ranked-falco.js and ranked-rest.js and how many moments each one stands for. usage: rkhealthfile.py <folder of the page>
import sys,zlib,base64,os,json,glob; D=sys.argv[1]; sys.argv=["x"]
import numpy as np,pandas as pd; from weigh import C,T,adtmix
R=pd.read_pickle("rk_final.pkl"); a=adtmix(R); so=np.load("rk_rows.npz")["so"]; at=np.full(len(R),-1); at[so]=np.arange(len(so)); Z=np.load("rk_health_rows.npz"); ix=Z["ix"]; pos=at[ix]; assert (pos>=0).all(); o=np.argsort(pos); pos=pos[o]; B=len(glob.glob("rkhq/*.json"))
H=np.zeros((25,len(ix),5,12),"u1")
for i,c in enumerate(C):
    h=np.concatenate([np.load(f"rkhealth/{b}_{c}.npy") for b in range(B)]).astype("f4").transpose(0,2,1); assert h.shape==(len(ix),19,12); h5=np.stack([h[:,0],h[:,1],h[:,T.index("adt49")],h[:,T.index("adt94")],np.einsum("sth,t->sh",h[:,2:],a)],1)[o]; H[i]=np.where(np.isfinite(h5),np.round(np.nan_to_num(h5)*4),255)
d=H.astype("i2"); d[...,1:]-=H[...,:-1].astype("i2"); d=(d&255).astype("u1"); st=np.diff(pos,prepend=0); assert st.max()<65536; pk=lambda a:base64.b64encode(zlib.compress(np.ascontiguousarray(a).tobytes(),9)).decode()
sh=[round(float(x),4) for x in Z["share"]]; f=D+"/ranked-health.js"; open(f,"w",encoding="utf-8").write("window.RHEALTH="+json.dumps(dict(n=len(ix),share=sh,cls=pk(Z["cls"][o].astype("u1")),ix=pk(st.astype("<u2")),V=pk(d.transpose(3,2,1,0))))+";\n"); print(len(ix),"moments",round(os.path.getsize(f)/1e6,2),"MB, share",sh,"no answer",int((H==255).any((0,2,3)).sum()))

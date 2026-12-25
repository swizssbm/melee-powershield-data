import json,numpy as np
from sit import load
AT=json.load(open("attrs.json"))
def rows(d):
    o=[]
    for r in d.itertuples():
        a=AT.get(r.who); 
        if a is None or not np.isfinite(r.cvx) or r.cvx==0: continue
        D=1 if r.cvx>0 else -1; top=a["dash"][3] if r.s0 in (20,21) else a["walk"][2]
        o.append(dict(who=r.who,s=int(r.s0),id=int(r.anim),fr=r.fr,face=int(r.face*D),w=r.gv*D/top,sx=r.sx*D,sy=r.sy,psx=r.psx*D,hp=r.hp,y=r.cdy,X=(r.cdx+r.cvx*(1-r.j))*D,k=int(r.age)+1,press=r.press,v=int(r.v),type=r.type,j=int(r.j),kind=int(r.kind),cvy=r.cvy,cv=abs(r.cvx),src=r.src,file=r.file,n=int(r.n),lag=int(r.lag),before=int(r.before),dn=int(r.dashn)))
    return o
if __name__=="__main__":
    d,_=load(); d=d[(d.kind==55)]; R=[r for r in rows(d) if abs(r["cvy"])<1e-6 and abs(r["cv"]-5)<1e-3 and r["type"] in ("reflected","blocked","bounced","hit") and r["press"] in ("digital","zps","adt") and r["lag"]<=1]
    print(len(R)); json.dump(R,open("real55.json","w"))

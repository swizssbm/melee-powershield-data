from prload import *
READY=set(range(14,19))|{20,21,23}|set(range(39,44))|set(range(70,75))
SLOW=[49,95,99,58,59,60,61,106,94,86,48,105,89,91,107,64,65,50,66,122]
def prep():
    d=load(); d=d[d.press.isin(["digital","zps","adt","late","held"])].copy(); d["t"]=d.tb.where(d.tb.notna(),d.j); d["ti"]=np.floor(d.t+.5).astype(int)
    d["lateby"]=[p[0] if isinstance(p,list) and p[2]==1 and p[1] in READY and h=="hit" else -1 for p,h in zip(d.pre,d.how)]
    d["g"]=d.jdel-d.t; d["sh"]=d.jage.notna()&(d.jdel>=17)&(d.jdel<=36); return d
if __name__=="__main__":
    d=prep(); up=d[d.up==1]
    # ordinary shielding of slow projectiles, from other people's replays: how the presses are spread
    b=up[(up.src=="zip")&up.kind.isin(SLOW)]; B=np.array([(b.ti==k).sum() for k in range(-1,31)],float); Bs=np.convolve(np.r_[B[0],B,B[-1]],np.ones(3)/3,"valid"); print("others slow",B.astype(int).tolist())
    for k in SLOW[:12]+["all"]:
        o=up[(up.src=="own")&((up.kind==k) if k!="all" else up.kind.isin(SLOW))]; A=np.array([(o.ti==q).sum() for q in range(-1,31)],float); lam=A[11:22].sum()/Bs[11:22].sum(); print(k,len(o),"share above ordinary by frames early 0..12:",[int(round(100*max(0,1-lam*Bs[q+1]/max(A[q+1],1)))) for q in range(0,13)])
    # do ordinary shields look different in other ways?
    for nm,s in (("own peak",up[(up.src=="own")&up.kind.isin(SLOW)&up.ti.between(0,3)]),("own early",up[(up.src=="own")&up.kind.isin(SLOW)&up.ti.between(9,16)]),("others 0-3",up[(up.src=="zip")&up.kind.isin(SLOW)&up.ti.between(0,3)]),("others 5-13",up[(up.src=="zip")&up.kind.isin(SLOW)&up.ti.between(5,13)])):
        bl=s[s.how.isin(["blocked","bounced"])]; print(nm,len(s),"press",s.press.value_counts(normalize=True).round(2).to_dict(),"kept after contact med",(bl.hold-bl.j).median(),"dash/run",round(s.s0.isin([20,21]).mean(),2))
    # Falco: earlier than 16 frames after the jump
    f=up[(up.kind==55)&up.sh]
    for a in (12,14,16,18,20): z=f[f.ti.between(-1,6)]; print("Falco presses under",a,"frames after the jump:",int((z.jage<a).sum()),"of",len(z))
    s=up[up.kind.isin(SLOW)&up.ti.between(-1,6)]
    for a in (12,14,16,18,20): print("slow presses under",a,"frames after the move began:",int((s.aage<a).sum()),"of",len(s))
    l=d[(d.kind==55)&(d.lateby>0)]; print("late after hit, able to shield:",{n:[int(((l.src==n)&(l.lateby==k)).sum()) for k in range(1,16)] for n in ("own","zip")}); l=d[d.kind.isin(SLOW)&(d.lateby>0)]; print("slow",{n:[int(((l.src==n)&(l.lateby==k)).sum()) for k in range(1,16)] for n in ("own","zip")}); l=d[(d.kind==54)&(d.lateby>0)]; print("Fox",{n:[int(((l.src==n)&(l.lateby==k)).sum()) for k in range(1,16)] for n in ("own","zip")})

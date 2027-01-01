"""window-explorer/plan-data.js for "Should you stand, crouch or dash?" on the simulation page, from out/<character>_<jump>.json (plans_run.py). usage, in the folder with out/: planpack.py <melee-ps folder>
One plan = the best press (and the best start of the dash) for Falco's jump, a character, stance, spacing, technique and choice of lasers. Order: field, jump (PLANS.JUMPS: in place, forward, forward out of a dash, back, back out of a dash), character, row, spacing, technique, choice. Shares are in half percents, 255 = there is no such plan."""
import sys,json,re,zlib,base64,numpy as np
from collections import Counter
M=sys.argv[1]; J=open(M+"/simulator/js/timings.js",encoding="utf-8").read(); USED=np.array(json.loads(re.search(r"USED=(\[.*?\])",J).group(1))); TIM=json.loads(re.search(r"TIM=(\[\[.*?\]\])",J).group(1))
WT=np.array([np.ones(49),USED,np.isin(range(49),[4,7,11]),[4<=t[0]<=6 for t in TIM]],float); WT/=WT.sum(1)[:,None]; C=json.loads(re.match(r".*?(\{.*\})",open(M+"/window-explorer/sim-data.js",encoding="utf-8").read(),re.S).group(1))["chars"]
ROW=[(0,0),(1,0),(2,0),(2,1),(3,0),(3,1)]; SP=[30,40,50,60,70,80,90]; F="dash press reflected past shield hit f_reflected f_past f_shield f_hit over all3 all12 f_all3 f_all12 b4 b5 b6".split(); B=np.full((len(F),5,25,6,7,4,4),255,"u1"); h=lambda x:int(round(200*float(x)))
for j,c,name in [(j,c,n) for j in range(5) for c,n in enumerate(C)]:
    R=json.load(open(f"out/{name}_{j}.json")); assert R["jump"]==j and R["c"]==name
    for p in R["out"]:
        w=WT[p["g"]].copy(); w[0]*=j<3; w/=w.sum(); # jumping back, B on frame 1 can't be done
        A=np.array(p["A"])/100@w; Z=np.array(p["Z"])/100@w if p["t"]==1 else np.zeros(4); jz=p.get("jz",[0,0,0]); r=np.array(p["A"][0])/100; v=[p["D"],p["F"],*map(h,A/A.sum()),*map(h,Z/max(Z.sum(),1e-9)),h(np.array(p["over"])/100@w),h(p["j"][0]),h(p["j"][2]),h(jz[0]),h(jz[2]),h(r[4]),h(r[7]),h(r[11])]
        B[:,j,c,ROW.index((p["kind"],p["late"])),p["sp"],p["t"],p["g"]]=v
print("plans",int((B[1]!=255).sum()),"of",B[1].size,"missing (jump, row, spacing): characters",{k:n for k,n in sorted(Counter((int(i[0]),ROW[i[2]],SP[i[3]]) for i in np.argwhere(B[1]==255)).items())}); s=base64.b64encode(zlib.compress(B.tobytes(),9)).decode(); open(M+"/window-explorer/plan-data.js","w",encoding="utf-8",newline="\n").write("window.PLANDATA="+json.dumps(dict(f=F,sp=SP,b=s),separators=(",",":"))+";\n"); print(len(s)//1000,"kB")

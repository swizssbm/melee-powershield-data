"""simulator/js/timings.js: Falco's 49 short hop laser timings and how often Falcos use each one.
How often: every short hop laser people shielded against on the real replays page (window-explorer/laser-heights.js gives the height, and the height gives the timing), each counted by how likely the press was a powershield attempt, like the page's own section about these lasers.
Two heights can be made in two ways (B 9 with a fast fall or B 13 without, B 10 or B 14). They are split like the lasers fired at somebody on the ground in Cody Schwab's replays: SPLIT.
Run it again after laserheights.py, then tools/build_fast.py. usage, from the melee-ps folder: python sweep/run/plans/timings.py"""
import json,re,zlib,base64,numpy as np
W="window-explorer/"; U=lambda s,t="u1":np.frombuffer(zlib.decompress(base64.b64decode(s)),t); load=lambda f:json.loads(re.sub(r'^[^=]*=(?=\{)|^.*?\]=(?=\{)',"",open(W+f,encoding="utf-8").read().strip().rstrip(";"),count=1))
TIM=[[1,0,18.85],[2,0,20.75],[3,14,17.25],[3,0,20.44],[4,14,13.75],[4,15,16.94],[4,0,19.96],[5,14,10.25],[5,15,13.44],[5,16,16.46],[5,0,19.31],[6,14,6.75],[6,15,9.94],[6,16,12.96],[6,17,15.81],[6,0,18.49],[7,15,6.44],[7,16,9.46],[7,17,12.31],[7,18,14.99],[7,0,17.5],[8,16,5.96],[8,17,8.81],[8,18,11.49],[8,19,14],[8,0,16.34],[9,17,5.31],[9,18,7.99],[9,19,10.5],[9,20,12.84],[9,0,15.01],[10,18,4.49],[10,19,7],[10,20,9.34],[10,21,11.51],[10,0,13.51],[11,20,5.84],[11,21,8.01],[11,22,10.01],[11,0,11.84],[12,21,4.51],[12,22,6.51],[12,23,8.34],[12,0,10],[13,23,4.84],[13,24,6.5],[13,0,7.99],[14,25,4.49],[14,0,5.81]]
SPLIT={(9,18):.216,(13,0):.784,(10,18):.958,(14,25):.042}
if __name__=="__main__":
    Y=np.load("data/sweep/simulation_windows.npz")["falco_heights"]; h=U(load("laser-heights.js")["h"]); P=np.concatenate([U(load(f)["sit"]["p"])/200. for f in ["match-data.js"]+[m+x+".js" for m in ("ranked-","ranked-mixed-") for x in ("falco","falco-diamond","falco-platinum","rest")]]); assert len(P)==len(h); ok=h>63
    f=np.bincount(h[ok]&63,P[ok],48)[1:]; use=np.array([f[int(np.abs(Y-y).argmin())]*SPLIT.get((b,ff),1) for b,ff,y in TIM]); use/=use.sum(); three=[4,7,11]; twelve=[i for i,t in enumerate(TIM) if 4<=t[0]<=6]; print("lasers",int(ok.sum()),"sum",round(f.sum()),"| the three",round(use[three].sum(),4),use[three].round(4),"| B 4 to 6",round(use[twelve].sum(),4)); assert sorted(np.argsort(-use)[:3].tolist())==three
    open("simulator/js/timings.js","w",encoding="utf-8",newline="\n").write(f"""// Falco's 49 short hop laser timings, and how often Falcos use each one. Made by sweep/run/plans/timings.py, don't change it by hand. tools/build_fast.py copies it to window-explorer
// TIM: frame of B (1 = his first frame in the air), frame of the fast fall (0 = none before the laser), height. USED: share of the short hop lasers people shielded against in all the replays of the data site, by likelihood
(function(G){{'use strict'; const TIM={json.dumps(TIM,separators=(",",":"))},USED={json.dumps([round(float(x),6) for x in use],separators=(",",":"))},LASERS={int(ok.sum())};
// which of them count: 0 all 49 the same, 1 as often as Falcos use them, 2 the three most common (B on 4, 5 and 6 with the first fast fall there is), 3 every one with B on 4, 5 or 6. WT = how much each counts
const THREE=[4,7,11],WT=[TIM.map(()=>1),USED,TIM.map((_,i)=>+THREE.includes(i)),TIM.map(t=>+(t[0]>=4&&t[0]<=6))].map(a=>Float64Array.from(a)),share=g=>WT[g].reduce((s,v,i)=>s+(v?USED[i]:0),0),pc=v=>Math.round(100*v)+'%';
const MIX=[[1,'As often as Falcos use them'],[2,'The 3 most common'],[3,'All 12 with B on frame 4 to 6'],[0,'All 49 the same']],MIXSAY=[
  'All 49 timings count the same, however rare they are.',
  `Each of the 49 timings counts as often as Falcos use it. Three of them are ${{pc(share(2))}} of the short hop lasers people shield against: B on frame 4, 5 or 6, each with the earliest fast fall there is (frame 14).`,
  `Only the three Falcos use most: B on frame 4, 5 or 6, each with the earliest fast fall there is (frame 14). Together they are ${{pc(share(2))}} of the short hop lasers people shield against.`,
  `Every timing with B on frame 4, 5 or 6, whenever the fast fall comes. Together they are ${{pc(share(3))}} of the short hop lasers people shield against. Each one counts the same here.`];
G.PSTIMES={{TIM,USED,LASERS,THREE,WT,MIX,MIXSAY,share}};
}})(typeof self!=='undefined'?self:window);
""")

// the equal-weight tables: every character x posture x laser height x technique x shield health, averaged over the frames of the posture and over every distance
(function(G){'use strict'; const W=G.SW;
const LAS=Object.entries(G.PSD.lasers).map(([id,l])=>({id:+id,y:l.y})).sort((a,b)=>a.id-b.id), HP1=[5,10,15,20,25,30,35,40,45,50,55,60], T1=['digital','zps',...Array.from({length:98},(_,i)=>'adt'+(43+i))], T2=['digital','zps','adt49','adt94','adt70','adt140'], HP2=Array.from({length:60},(_,i)=>i+1);
// how often each standing animation is showing if somebody stands still forever: the game picks the next one at random
const IDLE={bowser:[70,30],captain_falcon:[70,20,10],dr_mario:[70,30],falco:[50,50],fox:[70,30],ganondorf:[70,30],kirby:[80,20],luigi:[80,20],mario:[70,30],marth:[80,20],mewtwo:[34,33,33],mr_game_and_watch:[50,50],peach:[25,25,25,25],pichu:[70,20,10],roy:[80,20],sheik:[75,25],young_link:[70,20,10],zelda:[35,25,20,20]};
function idleShare(S){ const w=IDLE[S.Ch.name]||[100],n=w.length; let p=w.map(()=>1/n); for(let k=0;k<400;k++){ const q=w.map(()=>0); for(let i=0;i<n;i++) for(let j=0;j<n;j++){ if(i&&i===j) continue; q[j]+=p[i]*w[j]/(i?100-w[i]:100) } p=q } const t=p.map((v,i)=>{ S.R.has(2+i); return v*S.Ch.A[2+i].frames }),s=t.reduce((a,b)=>a+b); return t.map(v=>v/s) }
const thin=(k,m)=>{ if(k.length<=m) return k; const s=k.length/m; return Array.from({length:m},(_,i)=>k[Math.floor((i+.5)*s)]) };
// posture -> list of {T, key, o, w}
const MAX=60; const add=(o,t,keys,ex,w=1,m=MAX)=>{ const k=thin(keys,m); for(const key of k) o.push({T:t.T,key,o:{sx:0,sy:0,...ex},w:w/k.length}) };
const POST={ stand_front:S=>stand(S,-1), stand_back:S=>stand(S,1), crouch_front:S=>cr(S,-1,'keys'), crouch_back:S=>cr(S,1,'keys'), crouch_down:S=>cr(S,-1,'down'), stand_up:S=>cr(S,-1,'up'),
  walk_slow_to:S=>wk(S,-1,.3), walk_mid_to:S=>wk(S,-1,.6), walk_fast_to:S=>wk(S,-1,1), walk_slow_away:S=>wk(S,1,.3), walk_mid_away:S=>wk(S,1,.6), walk_fast_away:S=>wk(S,1,1),
  turn_to_face:S=>tn(S,1), turn_away:S=>tn(S,-1), landing_front:S=>{ const o=[],t=W.landing(S,-1); add(o,t,t.keys); return o }, landing_back:S=>{ const o=[],t=W.landing(S,1); add(o,t,t.keys); return o },
  dash_to:S=>ds(S,-1,1,4), dash_away:S=>ds(S,1,1,1), run_to:S=>rn(S,-1,1), run_away:S=>rn(S,1,1), teeter_front:S=>{ const o=[],t=W.teeter(S,-1); add(o,t,t.keys); return o }, teeter_back:S=>{ const o=[],t=W.teeter(S,1); add(o,t,t.keys); return o } };
const stand=(S,f)=>{ const o=[]; idleShare(S).forEach((w,i)=>{ const t=W.idle(S,2+i,f); add(o,t,t.keys,{},w,Math.max(12,Math.round(80*w))) }); return o }, cr=(S,f,k)=>{ const o=[],t=W.crouch(S,f); add(o,t,t[k],{sy:k==='up'?0:-1}); return o }, wk=(S,d,v)=>{ const o=[],t=W.walk(S,d,v); add(o,t,t.keys,{sx:d*v},1,40); return o }, rn=(S,d,v)=>{ const o=[],t=W.run(S,d,v); add(o,t,t.keys,{sx:d*v}); return o }, tn=(S,f0)=>{ const o=[],t=W.turn(S,f0); add(o,t,t.keys,{sx:-f0*.5}); return o };
// first: earliest dash frame a shield can come up on (4 out of standing, 1 out of a turn)
const ds=(S,d,v,first)=>{ const o=[],t=W.dash(S,d,v,60),end=Math.min(t.T.length-t.d0,t.run||99),k=W.range(t.d0+first,t.d0+end); add(o,t,k,{sx:d*v,face:d},1,99); return o };
// the same dashes and runs with the stick not pushed all the way: 80 to 95% for a dash, 65 to 95% for a run. dash_to_80 = 80%
for(const p of [80,85,90,95]){ POST['dash_to_'+p]=S=>ds(S,-1,p/100,4); POST['dash_away_'+p]=S=>ds(S,1,p/100,1) } for(const p of [65,75,85,95]){ POST['run_to_'+p]=S=>rn(S,-1,p/100); POST['run_away_'+p]=S=>rn(S,1,p/100) }
const presses=(S,T,H)=>{ const o=[]; for(const t of T) for(const h of H) o.push(W.press(S,t,h)); return o };
// one situation against one height: units of working positions for each way of pressing, turned into frames
function windows(S,e,y,P,Q,out,at,w,fr){ const L=W.before(S,e.T,e.key,y,P.r,P,true); if(!L.length) return; const F=fr,U=F.map(g=>W.body(g.H,y,P.r,P.v)),rel=P.v-e.T[e.key-1].gv; for(let i=0;i<Q.length;i++) out[at+i]+=w*W.reflect(L,F,U,Q[i],y,P)/rel }
async function grid(c,post){ const S=G.SS&&G.SS[c]||((G.SS||(G.SS={}))[c]=await W.load(c)); S.place(0); const Q=presses(S,T1,HP1).concat(presses(S,T2,HP2)),n=Q.length,out=new Float32Array(LAS.length*n),P=W.beam(); const E=POST[post](S); for(const e of E){ const fr=W.frames(S,e.T,e.key,e.o); LAS.forEach((l,i)=>windows(S,e,l.y,P,Q,out,i*n,e.w,fr)) } return {n:E.length,out} }
const b64=a=>{ const u=new Uint8Array(a.buffer); let s=''; for(let i=0;i<u.length;i+=32768) s+=String.fromCharCode(...u.subarray(i,i+32768)); return btoa(s) };
G.GRID={LAS,HP1,HP2,T1,T2,POST,grid,windows,presses,idleShare,b64,ds,stand,add};
})(self);

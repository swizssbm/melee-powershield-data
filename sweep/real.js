// A real moment played by any character, from the recorded frames before the press and not just the last one: what they did for up to 70 frames, how they moved, the stick after the press.
// The same character gets the recording itself. Another character does the same things in the same order, with their own animations, speeds and slides.
(function(G){'use strict'; const W=G.SW,{f}=G.PSE,{mv,concat}=G.PSS,K=17;
const LOOP=new Set([2,3,4,5,6,7,8,9,13,31,32,33]),SLIDE=s=>s===14||s===18||s>=39&&s<=43||s>=70&&s<=74;
const ST=0,ID=1,FR=2,GV=3,X=4,Y=5,FACE=6,LAG=7,SX=8,SY=9,Z=10,SAFE=12; // SAFE: 1 or 2 = can't be hit (just left a ledge or respawned, for example)
// the recording, turned so that the projectile flies towards +x
const turned=q=>{ if(q.R) return q.R; const D=q.D; return q.R=q.rows.map(r=>r?[r[0],r[1],r[2],r[3]*D,r[4]*D,r[5],r[6]*D,r[7],r[8]*D,r[9],r[10]*D,r[11],r[12]]:0) };
const slow=(k,p,v)=>{ const a=Math.abs(v),q=a>k.walk?f(k.fric*p(0x6C)):k.fric; return a<=q?0:f(v-Math.sign(v)*q) };
// how far somebody slides on the three frames after the press
const slides=(k,p,gv,dash)=>{ let v=Math.max(-k.term,Math.min(k.term,gv)); if(dash) v=f(v-f(v*p(0x54))); return [0,1,2].map(()=>v=slow(k,p,v)) };
const kin=Ch=>Ch.kin||(Ch.kin={fric:Ch.fric,walk:Ch.walkMax,term:Ch.F(0x138),burst:Ch.F(0x12C),a:Ch.F(0x130),b:Ch.F(0x134)});
// the recorded actions for another character. A = who really did it: {len: animation lengths, kin}
function translate(S,q,A){ const Ch=S.Ch,R=turned(q),H=R.length-3,p=Ch.pcd,k=kin(Ch),o=R.map(r=>r?r.slice():0),len=id=>S.R.has(id)?Ch.A[id].frames:0,other=q.who!==undefined&&q.who!==Ch.name;
  for(let i=H-1;i>=0;i--){ const r=R[i]; if(!r) break; let id=r[ID]; if(id>=3&&id<=6&&!len(id)) id=2; if(r[ST]>=341&&other){ const nx=o[i+1],L=len(2); o[i][ST]=14; o[i][ID]=2; o[i][FR]=i<H-1&&nx&&nx[ID]===2&&nx[ST]===14?(nx[FR]-1+L)%L:0; continue } // a special move belongs to one character: anybody else just stands
    const L=len(id),LA=A.len[r[ID]]||L; o[i][ID]=id; if(!L) continue; const nx=R[i+1],on=i<H-1&&nx&&nx[ST]===r[ST]&&nx[ID]===r[ID]&&o[i+1][FR]!==undefined;
    if(r[ID]>=2&&r[ID]<=5||r[ID]===31){ if(on&&nx[FR]>r[FR]){ let v=o[i+1][FR]-(nx[FR]-r[FR]); o[i][FR]=v<0?v+L:v } else o[i][FR]=r[FR]*L/LA }
    else if(LOOP.has(r[ID])) o[i][FR]=r[FR]*L/LA; else if([10,12,30].includes(r[ID])) o[i][FR]=Math.min(r[FR],L-1); else o[i][FR]=L===LA?r[FR]:r[FR]*L/LA }
  let was=0,g=0; for(let i=0;i<H;i++){ const r=R[i]; if(!r){ was=0; continue } const s=r[ST],ws=was?was[ST]:-1,dashing=s===20||s===21; let move=null;
    if(dashing){ const fresh=s===20&&was&&(ws!==20||r[FR]<was[FR]); if(fresh){ move=g; g=g*r[FACE]<0?f(g+f(r[FACE]*k.burst)):f(r[FACE]*k.burst) } else if(!was||ws!==20&&ws!==21) g=f(r[GV]/A.kin.term*k.term); else { const sx=r[SX]; if(!sx) g=S.accel(g,0,0,0)||0,g=Math.abs(g)<=f(k.fric*p(0x60))?0:f(g-Math.sign(g)*f(k.fric*p(0x60))); else { let ac=f(f(sx*k.a)+(sx>0?k.b:-k.b)); const goal=f(sx*k.term); if(s===21){ const z=g/goal; if(z>0&&z<1) ac=f(ac*f(f(1-z)*p(0x5C))) } g=S.accel(g,ac,goal,f(k.fric*p(0x60))) } } }
    else if(s>=15&&s<=17) g=f(r[GV]/A.kin.walk*k.walk); else if(s===18&&ws===20) g=slow(k,p,f(g-f(g*p(0x54)))); // turning straight out of a dash takes most of the speed away
    else if(SLIDE(s)&&was&&(SLIDE(ws)||ws>=15&&ws<=21)) g=slow(k,p,g); else g=r[GV];
    o[i][GV]=g; o[i].move=move===null?g:move; was=r }
  for(let i=H-2;i>=0;i--) if(o[i]&&o[i+1]) o[i][X]=o[i+1][X]-o[i+1].move;
  const dash=R[H-1][ST]===20,mine=slides(k,p,o[H-1][GV],dash),his=slides(A.kin,p,R[H-1][GV],dash); let x=0; for(let j=0;j<3;j++){ const a=R[H+j],b=R[H+j-1]; let push=a&&b&&!(q.stop<j)?a[X]-b[X]-his[j]:0; if(Math.abs(push)>1.2) push=0; x=f(x+mine[j]+push); o[H+j]=a?a.slice():(o[H+j-1]||o[H-1]).slice(); o[H+j][X]=x }
  return o }
// {T,key,F}: the frames before the press and the three shield frames, like the timelines in sweep.js. A left out = the same character
function make(S,q,A){ const Ch=S.Ch,own=!A,R=own?turned(q):translate(S,q,A),H=R.length-3,y0=S.y; const g={has:(i,k)=>k>=0&&!!R[k],st:(i,k)=>R[k][ST],anim:(i,k)=>R[k][ID],fr:(i,k)=>f(R[k][FR]),gv:(i,k)=>R[k][GV],x:(i,k)=>R[k][X],y:(i,k)=>R[k][Y],face:(i,k)=>R[k][FACE],lag:(i,k)=>R[k][LAG],depth:(i,k)=>R[k][Z]};
  // the pose already has swinging parts (Fox's tail) where they were on that frame. dy.S is where they go next
  const T=Array(K).fill(null),B=S.R.before(g,0,H,{log:{push:e=>{ const k=e[0]; if(k<-K) return; const dy=e[8],r=R[H+k]; T[K+k]={A:e[7].clone(),act:r[ST],x:r[X],y:r[Y],z:r[Z],gv:r[GV],face:S.R.points(g,0,H+k),fr:r[FR],safe:r[SAFE]} }}}); if(!B.A){ S.y=y0; return null }
  for(const e of T) if(e){ if(e.safe){ e.H=[]; continue } S.y=e.y; const P=S.root(e.A.clone(),e.x,e.face,e.z); for(let a=0;a<3;a++) P.s[3*Ch.sb+a]=1; Ch.has=[]; const M=Ch.world(P,0,0,0); e.hb=S.hurt(M); if(S.hyb&&(e.act===14||e.act===40)&&e.face<0) e.hy={c:mv(M[S.hyb],[0,0,0]),m:Float32Array.from(M[S.hyb])}; e.H=W.prep(S,e.hb,e.hy) }
  const last=R[H-1]; T.push({x:last[X],gv:last[GV]}); if(!T[K-1]) T[K-1]={x:last[X],gv:last[GV],H:[]};
  const g0=Ch.guardEnter(B.A.clone()),F=[]; let dS=B.G; const stop=own?Math.max(0,q.stop??9):9,at=j=>{ let r=Math.min(j,stop); while(r&&!R[H+r]) r--; return R[H+r]||last }; F.x0=at(0)[X];
  for(let j=0;j<3;j++){ const r=at(j),u=at(Math.max(0,j-1)),face=at(0)[FACE]; S.y=r[Y]; Ch.guardStep(g0,j>=Ch.N?1:f(j/Ch.N),u[SX],u[SY],face); const P=S.root(g0.P,r[X],face,r[Z]); if(dS) Ch.dynPut(dS,P); for(let a=0;a<3;a++) P.s[3*Ch.sb+a]=1; Ch.has=[]; const M=Ch.world(P,0,0,0); if(dS) dS=Ch.dynStep(dS,M,S.y); const m=S.flat?concat(S.flat,M[Ch.sb],new Float32Array(12)):Float32Array.from(M[Ch.sb]),a=[[1,0,0],[0,1,0],[.7,.7,0],[-.7,.7,0],[0,.7,.7]].map(v=>W.sig(m,v)); F.push({c:mv(M[Ch.sb],[0,0,0]),k:a[0],H:at(0)[SAFE]?[]:W.prep(S,S.hurt(M)),m:S.flat||Math.max(...a)/Math.min(...a)>1.0005?m:null}) }
  S.y=y0; return {T,key:K,F,real:true} }
// every real moment, played out by character c with every technique: the average number of frames that work. A = every character's animation lengths and speeds (real_kin.json).
// q.y = height of a level laser (Falco's, or Fox's with q.fox) and q.from = how far in front of the defender it was fired; q.f = the flight of anything else
async function run(c,rows,A){ const S=G.SS&&G.SS[c]||((G.SS||(G.SS={}))[c]=await W.load(c)); S.place(0); const T=G.ARCS.TT,out=new Float32Array(rows.length*T.length); rows.forEach((q,i)=>{ const z=make(S,q,A[q.who]),hp=Math.max(1,q.hp),at=i*T.length; if(!z){ out.fill(NaN,at,at+T.length); return }
  if(q.f){ G.ARC.real(S,z,q.f,T.map(t=>W.press(S,t,hp,q.dmg||3)),16,0).forEach((v,t)=>out[at+t]=v); return }
  const v=q.fox?7:5,age=Math.max(1,Math.round((-9-q.from)/v+1)),P=(q.fox?G.MATCH.FOXB:W.beam)(age<9?age:undefined),y=Math.round(q.y*1e4)/1e4,L=W.before(S,z.T,z.key,y,P.r,P); if(!L.length) return; const U=z.F.map(g=>W.body(g.H,y,P.r,P.v)),rel=P.v-z.T[z.key-1].gv; T.forEach((t,k)=>out[at+k]=W.reflect(L,z.F,U,W.press(S,t,hp),y,P)/rel) }); return out }
// the same moments with the shield at other healths: run() for each value in HP. Everything but the shield's size stays as it was. Returns moments x HP x techniques
async function healths(c,rows,A,HP,TT){ const S=G.SS&&G.SS[c]||((G.SS||(G.SS={}))[c]=await W.load(c)); S.place(0); const n=HP.length*TT.length,out=new Float32Array(rows.length*n),PQ=new Map(),presses=dmg=>{ let Q=PQ.get(dmg); if(!Q) PQ.set(dmg,Q=HP.flatMap(h=>TT.map(t=>W.press(S,t,h,dmg)))); return Q };
  rows.forEach((q,i)=>{ const z=make(S,q,A[q.who]),at=i*n; if(!z){ out.fill(NaN,at,at+n); return }
    if(q.f){ G.ARC.real(S,z,q.f,presses(q.dmg||3),16,0).forEach((v,t)=>out[at+t]=v); return }
    const v=q.fox?7:5,age=Math.max(1,Math.round((-9-q.from)/v+1)),P=(q.fox?G.MATCH.FOXB:W.beam)(age<9?age:undefined),y=Math.round(q.y*1e4)/1e4,L=W.before(S,z.T,z.key,y,P.r,P); if(!L.length) return; const U=z.F.map(g=>W.body(g.H,y,P.r,P.v)),rel=P.v-z.T[z.key-1].gv; presses(3).forEach((p,k)=>out[at+k]=W.reflect(L,z.F,U,p,y,P)/rel) }); return out }
G.REAL={make,translate,turned,kin,run,healths};
})(self);

// "Should you stand, crouch or dash?": what happens to each of Falco's 49 short hop timings when somebody stands, crouches or dashes and presses on one chosen frame.
// Falco takes off GAP units away: straight up, or drifting forward or back (JUMPS). Frames count from the first frame of his jumpsquat (= 1). A dash starts on a chosen frame of that count too.
// Same poses, shields and order of checks as sweep.js, but one laser position at a time, and followed until the laser is gone
(function(G){'use strict'; const W=G.SW,D=G.PSDRIFT,TI=D.TIM,N=TI.length,TECH=['digital','zps','adt49','adt94'],GUN=D.GUN[0],HR=W.LASER.r,FAR=45;
const BEAM=[]; const beam=k=>k>=9?BEAM[99]||(BEAM[99]=W.beam()):BEAM[k+60]||(BEAM[k+60]=W.beam(k));
// what a laser can do. PAST = never touches you or your shield. OWN = stopped by Link's or Young Link's own shield
const REFL=0,PAST=1,OWN=2,BLOCK=3,HIT=4;
// body and own shield of one frame at the height of timing a, as stretches along the floor
const shape=(S,e,a)=>{ const M=e.pu||(e.pu=[]); let u=M[a]; if(!u){ if(!e.h1){ S.body(e); e.h1=W.prep(S,e.hb); e.h2=e.hy?W.prep(S,[],e.hy):null } u=M[a]=[W.body(e.h1,TI[a].y,HR,5),e.h2?W.body(e.h2,TI[a].y,HR,5):[]] } return u };
// does the laser (at X0 on the press frame) touch stretch u on frame n after the press?
const meets=(u,X0,n,P)=>{ for(let h=0;h<4;h++){ if(!P.live(n)) return false; const lo=-5*n+P.off(n,h),hi=-5*(n-1)+P.off(n-1,h); for(let i=0;i<u.length;i+=2) if(X0>u[i]+lo&&X0<u[i+1]+hi) return true } return false };
// E = {T, key, o, loop: [first, number of frames] of an animation that goes on for ever}
const at=(E,n)=>{ const T=E.T,i=E.key+n; if(i<0) return T[0]; if(i<T.length&&(!E.loop||i<E.loop[0]+E.loop[1])) return T[i]; return E.loop?T[E.loop[0]+(i-E.loop[0])%E.loop[1]]:null };
// without a shield. X0 = where the laser is on frame 0
function bare(S,E,a,X0,k,from,to){ const P=beam(Math.max(-60,k)); for(let n=Math.max(from,1-k);n<=to;n++){ const e=at(E,n); if(!e) return n<0?HIT:-1; const d=X0+5*n-e.x; if(d<-FAR) continue; if(d>FAR) return PAST; const u=shape(S,e,a); if(u[1].length&&meets(u[1],X0,n,P)) return OWN; if(u[0].length&&meets(u[0],X0,n,P)) return HIT } return -1 }
// the shield that comes up on E.key: three exact frames for the reflect, then the whole time it stays up
function guard(S,E){ if(E.g) return E.g; const c=W.guard(S,E.T,E.key,E.o),L=[]; for(let j=0;j<40;j++){ const g=S.guardFrame(c,Math.min(j,26)); L.push(j<=26?{c:g.c,k:W.sig(g.m,[1,0,0]),H:W.prep(S,g.hb),u:[]}:L[26]) } return E.g={F:W.frames(S,E.T,E.key,E.o),L,U:[],R:new Map()} }
const QS=new Map(),seqs=(S,hp)=>{ const id=S.Ch.name+hp; let q=QS.get(id); if(!q) QS.set(id,q=TECH.map(t=>({p:W.press(S,t,hp),s:S.shieldSeq(t,false,hp)}))); return q };
// every technique at once: o[t] = what happens to the laser when the press comes on frame E.key. k = its age on that frame
function press(S,E,a,X0,k,hp,o){ const y=TI[a].y,P=beam(k),b=bare(S,E,a,X0,k,-60,-1); if(b>=0){ o.fill(b); return o } const g=guard(S,E),Q=seqs(S,hp); let UF=null;
  for(let t=0;t<4;t++){ let r=-1; if(Math.abs(X0-g.F[0].c[0])<62){ UF=UF||g.U[a]||(g.U[a]=g.F.map(z=>W.body(z.H,y,P.r,5))); if(W.reflect([X0-1e-4,X0+1e-4],g.F,UF,Q[t].p,y,P)>1e-4) r=REFL }
    for(let j=0;r<0;j++){ const z=g.L[Math.min(j,39)],d=X0+5*j-z.c[0]; if(d<-FAR) continue; if(d>FAR){ r=PAST; break } const s=Q[t].s[Math.min(j,Q[t].s.length-1)],dy=y-z.c[1]; if(!P.live(j)) continue;
      if(s.sh){ const R=P.r+z.k*s.s,w=R*R-dy*dy-z.c[2]*z.c[2]; if(w>0){ const v=Math.sqrt(w); if(meets([z.c[0]-v,z.c[0]+v],X0,j,P)){ r=BLOCK; break } } } const u=z.u[a]||(z.u[a]=W.body(z.H,y,P.r,5)); if(u.length&&meets(u,X0,j,P)) r=HIT } o[t]=r }
  return o }
// ---------- the four things to do ----------
const thin=(k,m)=>k.length<=m?k:Array.from({length:m},(_,i)=>k[Math.floor((i+.5)*k.length/m)]);
// standing and crouching: every idle animation, as often as it shows. w = how much each counts
function still(S,crouch,m){ const o=[]; if(crouch){ const c=W.crouch(S,-1),K=c.keys; for(const key of thin(K,m)) o.push({T:c.T,key,o:{sx:0,sy:-1},loop:[K[0],K.length],w:1}) } else G.GRID.idleShare(S).forEach((w,i)=>{ const c=W.idle(S,2+i,-1),K=c.keys,L=thin(K,Math.max(4,Math.round(m*w))); for(const key of L) o.push({T:c.T,key,o:{sx:0,sy:0},loop:[K[0],K.length],w:w/L.length}) }); const s=o.reduce((a,e)=>a+e.w,0); for(const e of o) e.w/=s; return o }
// dir -1 = towards Falco, 1 = away. Entry d = the press comes on dash frame d. Towards him a shield can come up from frame 5 on, away from him from frame 2 on: earlier presses roll or come out a frame late without reflecting
function dashes(S,dir){ const c=W.dash(S,dir,1,70),o=[]; for(let d=dir<0?5:2;d<=40&&c.d0+d-1<c.T.length;d++) o[d]={T:c.T,key:c.d0+d-1,o:{sx:dir,sy:0,face:dir},w:1}; return {L:o,T:c.T,d0:c.d0,run:c.run} }
// Falco's five jumps: [how the stick goes (PSDRIFT.WAYS: 0 neutral, 1 back, 2 forward), his speed on the ground when he takes off]. + is toward the defender.
// 1.02 is what is left of a run or a dash at the end of his jumpsquat: in real matches three in four Falcos who jump while moving have exactly that
const JUMPS=[[0,0],[2,0],[2,1.02],[1,0],[1,-1.02]];
// how far he has come on every frame in the air, per timing. null = that timing can't be done (B on frame 1 of a back jump: no room to turn him round). He stays where he lands
const PATH=JUMPS.map(([way,gv])=>TI.map(t=>{ const s=D.stick(way,t,null); if(!s) return null; const L=[0]; let v=D.jump(Math.fround(gv),s(0)),x=0; for(let k=1;k<90;k++){ if(k>1) v=D.step(v,s(k)); if(k<=t.b+11||k<60&&t.h[k]>0) x+=v; L.push(x) } return L })),
  SHIFT=PATH.map(J=>J.map((L,a)=>L?L[TI[a].b+11]:NaN)); // from the take-off to where he fires
// where the laser of timing a is on frame F, seen from where the defender started. j = Falco's jump
const pos=(a,F,gap,j=0)=>{ const k=F-TI[a].b-16; return [-gap+SHIFT[j][a]+GUN+5*(k-1),k] };
// how much closer Falco himself has come on frame F (B on 5, earliest fast fall)
const moved=(F,j)=>PATH[j][7][Math.max(0,Math.min(89,F-5))];
G.PLANS={TI,TECH,N,REFL,PAST,OWN,BLOCK,HIT,bare,press,still,dashes,pos,at,JUMPS,PATH,SHIFT,moved};
})(self);

// the bulk simulator for projectiles that rise, fall or home in. A flight is a list of frames [x, y, hitbox radius, can be reflected, first frame],
// mirrored so it travels towards +x. For every press frame it works out the whole stretch of sideways shifts of the flight that reflect
(function(G){'use strict'; const W=G.SW,{cut,take}=W;
// shifts for which a hitbox of radius r moving from p to q touches the bar a-b (radius rb)
const E2=[0,0]; function sweep(a,b,rb,p,q,r){ const R=(r+rb)*(r+rb),dy=q[1]-p[1],dx=q[0]-p[0]; if(Math.abs(dy)<1e-6){ const c=cut(a,b,R,p[1]); if(!c) return null; E2[0]=c[0]-Math.max(p[0],q[0]); E2[1]=c[1]-Math.min(p[0],q[0]); return E2 }
  let lo=1e9,hi=-1e9,sl=0,sh=0; const at=(s,k)=>{ const c=cut(a,b,R,p[1]+dy*s); return c?c[k]-p[0]-dx*s:null }; const N=8; for(let i=0;i<=N;i++){ const s=i/N,c=cut(a,b,R,p[1]+dy*s); if(!c) continue; const x=p[0]+dx*s; if(c[0]-x<lo){ lo=c[0]-x; sl=s } if(c[1]-x>hi){ hi=c[1]-x; sh=s } } if(lo>hi) return null;
  for(const k of [0,1]){ let s0=k?sh:sl,h=.5/N; for(let i=0;i<4;i++){ for(const s of [s0-h,s0+h]){ if(s<0||s>1) continue; const v=at(s,k); if(v===null) continue; if(k?v>hi:v<lo){ if(k) hi=v; else lo=v; s0=s } } h/=2 } } E2[0]=lo; E2[1]=hi; return E2 }
const seg=(f,i)=>{ const q=f[i]; if(!q||i<0) return null; const p=f[i-1]; return {p:q[4]||!p?q:p,q,r:q[2],refl:q[3]} };
function body(H,s,dx,L){ for(const h of H){ const c=sweep(h.a,h.b,h.r*h.k,s.p,s.q,s.r); if(c) L.push(c[0]+dx,c[1]+dx) } }
const bodyAt=(S,e)=>{ if(!e.H){ S.body(e); e.H=W.prep(S,e.hb,e.hy) } return e.H };
// e = {T,key,o}: what the defender does. f = flight. m = flight frame of the press. vd = the defender's speed. Q = ways of pressing. Returns, for each, the list of shifts that reflect.
// Shifts are counted from the flight's recorded place on frame m0, so different press frames can be added up
function presses(S,e,f,m,Q,F,m0,ref,lim,B){ const T=e.T,vd=T[e.key-1].gv,off=ref-vd*(m-m0); let L=[-lim,lim]; for(let n=-16;n<0;n++){ const s=seg(f,m+n); if(!s) continue; const t=T[e.key+n]; if(!t) continue; const own=e.real||n>=-3,u=own?t:T[Math.max(0,e.key-4)],kk=own?(m+n)*32-n:(m+n)*32+31; let c=B.get(kk); if(!c){ c=[]; body(bodyAt(S,u),s,-u.x,c); B.set(kk,c) } for(let i=0;i<c.length;i+=2) take(L,c[i]+t.x-off,c[i+1]+t.x-off) } if(!L.length) return null;
  const C=[]; for(let j=0;j<3;j++){ const s=seg(f,m+j); if(!s){ C.push(null); continue } const b=[]; body(F[j].H,s,-off,b); C.push({s,b}) }
  return Q.map(q=>{ const got=[]; if(!q.ok) return got; const l=L.slice(); for(let j=0;j<=q.last;j++){ const c=C[j],g=F[j],p=q[j]; if(p.broke) break; if(!c) continue; const z=p.s*g.k; if(p.refl&&c.s.refl){ const w=sweep(g.c,g.c,.75*z,c.s.p,c.s.q,c.s.r); if(w) take(l,w[0]-off,w[1]-off,got) } if(p.sh){ const w=sweep(g.c,g.c,z,c.s.p,c.s.q,c.s.r); if(w) take(l,w[0]-off,w[1]-off) } for(let i=0;i<c.b.length;i+=2) take(l,c.b[i],c.b[i+1]) } return got }) }
const inside=(g,a,b)=>{ let m=0; for(let i=0;i<g.length;i+=2){ const x=Math.max(a,g[i]),y=Math.min(b,g[i+1]); if(y>x) m+=y-x } return m };
// average number of working frames when the flight comes in where it really did (give or take half a frame of its own movement)
function real(S,e,f,Q,m0,x0){ const F=e.F||W.frames(S,e.T,e.key,e.o),ref=e.T[e.key-1].x+F.x0+(x0||0),v=f[m0]&&f[m0-1]?Math.abs(f[m0][0]-f[m0-1][0]):2,d=Math.max(1,v/2),out=Q.map(()=>0),B=new Map(); for(let m=Math.max(1,m0-15);m<=m0+15;m++){ if(!f[m]&&!f[m+1]&&!f[m+2]) continue; const r=presses(S,e,f,m,Q,F,m0,ref,d+.01,B); if(r) r.forEach((g,i)=>{ out[i]+=inside(g,-d,d)/(2*d) }) } return out }
// the same flight slid to every distance at which it would hit somebody who does nothing. Split by the frame (and so the height) it would hit on
function slide(S,e,f,Q,m0){ const F=W.frames(S,e.T,e.key,e.o),ref=e.T[e.key-1].x+F.x0,vd=e.T[e.key-1].gv,H=bodyAt(S,e.T[e.key-1]),px=e.T[e.key-1].x,P=[]; let L=[-150,150]; for(let m=1;m<f.length;m++){ const s=seg(f,m); if(!s) continue; const c=[],got=[]; body(H,s,-px,c); for(let i=0;i<c.length;i+=2) take(L,c[i]+vd*(m-m0),c[i+1]+vd*(m-m0),got); if(got.length&&m>=9&&f[m][3]) P.push({m,got,y:(s.p[1]+s.q[1])/2,vx:s.q[0]-s.p[0],vy:s.q[1]-s.p[1],n:got.reduce((a,v,i)=>a+(i&1?v:-v),0),w:Q.map(()=>0)}) }
  if(!P.length) return P; const lo=P[0].m-14,hi=P[P.length-1].m+2,B=new Map(); for(let m=Math.max(1,lo);m<=Math.min(f.length-1,hi);m++){ const r=presses(S,e,f,m,Q,F,m0,ref,150,B); if(!r) continue; r.forEach((g,i)=>{ if(g.length) for(const p of P) for(let k=0;k<p.got.length;k+=2) p.w[i]+=inside(g,p.got[k],p.got[k+1]) }) } return P }
G.ARC={sweep,presses,real,slide};
})(self);

// Which projectiles would hit, which would miss but could still be caught by a ZPS (near misses), and on how many frames each technique works on both.
// Uses the same shapes and order of checks as sweep.js (level lasers) and arcs.js (everything else).
(function(G){'use strict'; const W=G.SW,A=G.ARC,{take}=W;
const range=(a,b)=>Array.from({length:b-a},(_,i)=>a+i);
// ---------- lists of stretches [a0,b0,a1,b1,...] ----------
const uni=l=>{ const q=[]; for(let i=0;i<l.length;i+=2) if(l[i+1]>l[i]) q.push([l[i],l[i+1]]); q.sort((a,b)=>a[0]-b[0]); const o=[]; for(const [a,b] of q){ const n=o.length; if(n&&a<=o[n-1]){ if(b>o[n-1]) o[n-1]=b } else o.push(a,b) } return o };
const inside=(l,a,b)=>{ let m=0; for(let i=0;i<l.length;i+=2){ if(l[i]>=b) break; const x=l[i]>a?l[i]:a,y=l[i+1]<b?l[i+1]:b; if(y>x) m+=y-x } return m };
const size=l=>{ let m=0; for(let i=0;i<l.length;i+=2) m+=l[i+1]-l[i]; return m };
const minus=(l,k)=>{ const o=l.slice(); for(let i=0;i<k.length;i+=2) take(o,k[i],k[i+1]); return o };
const both=(l,k)=>{ const o=[]; for(let i=0;i<l.length;i+=2) for(let j=0;j<k.length;j+=2){ const a=Math.max(l[i],k[j]),b=Math.min(l[i+1],k[j+1]); if(b>a) o.push(a,b) } return o };
const load=async c=>{ const S=G.SS&&G.SS[c]||((G.SS||(G.SS={}))[c]=await W.load(c)); S.place(0); return S };
// ---------- part 1: level lasers, on every frame of a stance ----------
// a stance as whole timelines. loop = it repeats (standing, crouching, running). A dash is one stretch of frames
const loop=(t,w,o)=>({T:t.T,keys:t.keys,w,o:{sx:0,sy:0,...o},loop:true});
const st=(S,f)=>G.GRID.idleShare(S).map((w,i)=>loop(W.idle(S,2+i,f),w)), cr=(S,f)=>[loop(W.crouch(S,f),1,{sy:-1})], rn=(S,d,v=1)=>[loop(W.run(S,d,v),1,{sx:d*v})], wk=(S,d,v)=>[loop(W.walk(S,d,v),1,{sx:d*v})];
const ds=(S,d,first,v=1)=>{ const t=W.dash(S,d,v,60),end=Math.min(t.T.length-t.d0,t.run||99); return [{T:t.T,keys:range(t.d0+first,t.d0+end),w:1,o:{sx:d*v,sy:0,face:d},loop:false}] };
// something that happens once (turning, landing, going in and out of a crouch). If its timeline ends there, the last pose is held for the lasers still on their way
const once=(T,keys,o)=>[{T:T.concat(Array(18).fill(T[T.length-1])),keys,w:1,o:{sx:0,sy:0,...o},loop:false}], tn=(S,f)=>{ const t=W.turn(S,f); return once(t.T,t.keys,{sx:-f*.5}) }, ld=(S,f)=>{ const t=W.landing(S,f); return once(t.T,t.keys) };
const LINES={stand_front:S=>st(S,-1),stand_back:S=>st(S,1),crouch_front:S=>cr(S,-1),crouch_back:S=>cr(S,1),dash_to:S=>ds(S,-1,4),dash_away:S=>ds(S,1,1),run_to:S=>rn(S,-1),run_away:S=>rn(S,1),
  crouch_down:S=>{ const t=W.crouch(S,-1); return once(t.T,t.down,{sy:-1}) },stand_up:S=>{ const t=W.crouch(S,-1); return once(t.T,t.up) },walk_slow_to:S=>wk(S,-1,.3),walk_mid_to:S=>wk(S,-1,.6),walk_fast_to:S=>wk(S,-1,1),walk_slow_away:S=>wk(S,1,.3),walk_mid_away:S=>wk(S,1,.6),walk_fast_away:S=>wk(S,1,1),
  turn_to_face:S=>tn(S,1),turn_away:S=>tn(S,-1),landing_front:S=>ld(S,-1),landing_back:S=>ld(S,1),teeter_front:S=>[loop(W.teeter(S,-1),1)],teeter_back:S=>[loop(W.teeter(S,1),1)]};
for(const p of [80,85,90,95]){ LINES['dash_to_'+p]=S=>ds(S,-1,4,p/100); LINES['dash_away_'+p]=S=>ds(S,1,1,p/100) } for(const p of [65,75,85,95]){ LINES['run_to_'+p]=S=>rn(S,-1,p/100); LINES['run_away_'+p]=S=>rn(S,1,p/100) }
const shapes=(S,e)=>{ if(!e.H){ S.body(e); e.H=W.prep(S,e.hb,e.hy) } return e.H };
// where the body and Link's own shield are touched at height y on one frame
function touch(S,e,y,P){ const m=e.t2||(e.t2=new Map()),k=y+1000*P.v; let u=m.get(k); if(!u){ const H=shapes(S,e),n=e.hy?H.length-1:H.length; u=[W.body(H.slice(0,n),y,P.r,P.v),e.hy?W.body(H.slice(n),y,P.r,P.v):[]]; m.set(k,u) } return u }
// A laser is named by c = where it would be on frame 0 of the timeline, so one laser keeps its name on every press frame.
// Per height: HEAD numbers, then for each way of pressing the working frames on lasers that would hit / near misses / ones Link's shield stops / all.
const HEAD=20; // share that would hit, near miss, stopped by Link's shield; then for normal, ZPS, ADT49, ADT94: share with a working frame among those three and among the rest; then would hit and ZPS works but normal never does
function laser(S,post,hs,P,Q,full){ const n=Q.length,wd=HEAD+4*n,out=new Float64Array(hs.length*wd);
  for(const l of LINES[post](S)){ const T=l.T,K=l.keys,N=K.length,v=P.v,k0=K[0],k1=K[N-1],F=K.map(k=>W.frames(S,T,k,l.o)),rel=K.map(k=>v-T[k-1].gv);
    const lo=l.loop?0:T[k1].x-v*(k1+.5),hi=l.loop?rel[0]*N:T[k0].x-v*(k0-.5),per=hi-lo;
    const put=l.loop?(o,a,b)=>{ if(b-a>=per){ o.push(0,per); return } const k=Math.floor(a/per)*per; a-=k; b-=k; if(b>per) o.push(a,per,0,b-per); else o.push(a,b) }:(o,a,b)=>o.push(a,b);
    const share=q=>(l.loop?size(q):inside(q,lo,hi))/per, fr=l.loop?K:range(Math.max(1,k0-17),Math.min(T.length,k1+18));
    hs.forEach((y,hi)=>{ const o=hi*wd,B=[],Y=[]; for(const t of fr){ const [b,g]=touch(S,T[t],y,P); for(let h=0;h<P.n;h++){ const z=P.off(0,h); for(let i=0;i<b.length;i+=2) put(B,b[i]-v*t+z,b[i+1]-v*(t-1)+z); for(let i=0;i<g.length;i+=2) put(Y,g[i]-v*t+z,g[i+1]-v*(t-1)+z) } }
      const HY=uni(Y),TO=uni(B.concat(Y)),HIT=minus(TO,HY);
      const L=K.map(k=>W.before(S,T,k,y,P.r,P,true)),U=K.map((k,i)=>F[i].map(g=>W.body(g.H,y,P.r,v)));
      const works=(q,i)=>{ const g=[],c=[]; if(L[i].length) W.reflect(L[i],F[i],U[i],q,y,P,g); for(let j=0;j<g.length;j+=2) put(c,g[j]-v*K[i],g[j+1]-v*K[i]); return c };
      const C=full.map(t=>{ const a=[]; for(let i=0;i<N;i++) a.push(...works(Q[t],i)); return uni(a) }),NE=minus(C[1],TO),S3=[HIT,NE,HY];
      S3.forEach((s,i)=>out[o+i]+=l.w*share(s)); C.forEach((c,t)=>{ let r=share(c); S3.forEach((s,i)=>{ const x=share(both(c,s)); r-=x; out[o+3+t*4+i]+=l.w*x }); out[o+3+t*4+3]+=l.w*r }); out[o+19]+=l.w*share(minus(both(C[1],HIT),C[0]));
      for(let t=0;t<n;t++){ let a=0,b=0,g=0,m=0; for(let i=0;i<N;i++){ const c=works(Q[t],i),r=1/rel[i]; for(let j=0;j<c.length;j+=2){ const x=c[j],z=c[j+1]; m+=(z-x)*r; a+=inside(HIT,x,z)*r; if(NE.length) b+=inside(NE,x,z)*r; if(HY.length) g+=inside(HY,x,z)*r } } const k=o+HEAD+4*t,w=l.w/N; out[k]+=a*w; out[k+1]+=b*w; out[k+2]+=g*w; out[k+3]+=m*w } }) }
  return Float32Array.from(out) }
// ways: [technique, shield health]. full = where normal, ZPS, ADT49 and ADT94 at full shield are in that list
async function lasers(c,post,hs,ways,full,fox){ const S=await load(c); return laser(S,post,hs,fox?G.MATCH.FOXB():W.beam(),ways.map(([t,h])=>W.press(S,t,h)),full) }
// ---------- part 2: everything that isn't a level laser. A recorded flight is moved up or down by dy, and sideways by every distance ----------
const LEN=34, EXT=25, HIT0=17, NEAR0=5, NEAR1=22, PRESS=40; // recorded frames, and how far each flight is carried on to see whether it would still have hit
function extend(f){ const o=f.slice(0,LEN+1),a=o[LEN]||o[LEN-1]||o[LEN-2]; let n=o.length-1; while(n>0&&!o[n]) n--; o.length=n+1; const p=o[n],q=o[n-1],r=o[n-2]; if(!a||!p||!q||!r) return o; let vx=p[0]-q[0],vy=p[1]-q[1],ay=vy-(q[1]-r[1]); if(Math.abs(ay)>.3) ay=0; let x=p[0],y=p[1]; for(let i=0;i<EXT;i++){ vy+=ay; x+=vx; y+=vy; if(y<p[2]*.5&&vy<0){ y=p[2]*.5; vy=-vy } o.push([x,y,p[2],p[3],0]) } return o }
// sideways shifts for which a hitbox (radius r) moving from p to q touches the bar a-b (radius rb), worked out directly: the bar and the path span a flat
// four-sided shape, and a line leaves that shape's surroundings at an edge or at a face. (arcs.js looks for the same two ends by trying points along the path)
const {cut}=W,EA=[0,0,0],EB=[0,0,0],E2=[0,0]; let LO=0,HI=0; const edge=(x0,y0,z0,x1,y1,z1,q)=>{ EA[0]=x0; EA[1]=y0; EA[2]=z0; EB[0]=x1; EB[1]=y1; EB[2]=z1; const c=cut(EA,EB,q,0); if(c){ if(c[0]<LO) LO=c[0]; if(c[1]>HI) HI=c[1] } };
function sweep(a,b,rb,p,q,r){ const R=r+rb,q2=R*R,ax=a[0]-p[0],ay=a[1]-p[1],az=a[2],dx=q[0]-p[0],dy=q[1]-p[1]; LO=1e9; HI=-1e9; if(a===b){ edge(ax,ay,az,ax-dx,ay-dy,az,q2) } else { const bx=b[0]-p[0],by=b[1]-p[1],bz=b[2],ux=bx-ax,uy=by-ay,uz=bz-az; edge(ax,ay,az,bx,by,bz,q2); if(dx||dy){ edge(ax-dx,ay-dy,az,bx-dx,by-dy,bz,q2); edge(ax,ay,az,ax-dx,ay-dy,az,q2); edge(bx,by,bz,bx-dx,by-dy,bz,q2);
    const nx=uz*dy,ny=-uz*dx,nz=uy*dx-ux*dy; if(Math.abs(nx)>1e-9){ const nn=Math.hypot(nx,ny,nz),uu=ux*ux+uy*uy+uz*uz,vv=dx*dx+dy*dy,uv=-(ux*dx+uy*dy),D=uu*vv-uv*uv; for(const s of [-R,R]){ const x=(s*nn+ny*ay+nz*az)/nx,k=s/nn,wx=x-k*nx,wy=-ay-k*ny,wz=-az-k*nz,wu=wx*ux+wy*uy+wz*uz,wv=-(wx*dx+wy*dy),i=(wu*vv-wv*uv)/D,j=(wv*uu-wu*uv)/D; if(i>=0&&i<=1&&j>=0&&j<=1){ if(ax+x<LO) LO=ax+x; if(ax+x>HI) HI=ax+x } } } } }
  if(LO>HI) return null; E2[0]=LO; E2[1]=HI; return E2 }
const seg=(f,i,d)=>{ const q=f[i]; if(!q||i<0) return null; const p=f[i-1],s=q[4]||!p?q:p; return {p:[s[0],s[1]+d],q:[q[0],q[1]+d],r:q[2],refl:q[3]} };
function bars(H,s,dx,L){ if(s.p[1]!==s.q[1]) return shape(H,s,dx,L); const k=s.p[1]+'|'+s.r+'|'+(s.q[0]-s.p[0]).toFixed(4),M=H.lev||(H.lev=new Map()); let c=M.get(k); if(!c){ if(M.size>400) M.clear(); c=uni(shape(H,{...s,p:[0,s.p[1]],q:[s.q[0]-s.p[0],s.q[1]]},0,[])); M.set(k,c) } const d=dx-s.p[0]; for(const v of c) L.push(v+d); return L }
function shape(H,s,dx,L){ const lo=Math.min(s.p[1],s.q[1])-s.r,hi=Math.max(s.p[1],s.q[1])+s.r; for(const h of H){ if(h.odd){ for(const x of A.reach(A.need(h.a,h.b,h.m,s.p,s.q,s.r,h.r),h.r)) L.push(x+dx); continue } /* a squashed shape, see arcs.js */ const r=h.r*h.k; if(Math.min(h.a[1],h.b[1])-r>hi||Math.max(h.a[1],h.b[1])+r<lo) continue; const c=sweep(h.a,h.b,r,s.p,s.q,s.r); if(c) L.push(c[0]+dx,c[1]+dx) } return L }
const NONE={lo:0,o:[]};
const poses=(S,all,i,n=4)=>all.length<=n?all:Array.from({length:n},(_,j)=>all[Math.floor((j+(i*.618034)%1)/n*all.length)]);
// adds into out: per kind, group (0 would hit, 1 near miss, 2 Link's shield), height slot: [amount, working frames per way]
function flight(S,e,f,d,Q,zi,out,base,slots,step,wt){ const T=e.T,k=e.key,F=e.F||(e.F=W.frames(S,T,k,e.o)),x0=T[k-1].x,vd=T[k-1].gv,ref=x0+F.x0,n=Q.length,top=F.some(g=>g.m)?A.big(Q):0,wd=n+1,H=shapes(S,T[k-1]),hy=T[k-1].hy?H.length-1:H.length,HB=T[k-1].hy?H.slice(0,hy):H,HS=T[k-1].hy?H.slice(hy):null,M=f.length;
  const SG=[]; for(let m=0;m<M;m++) SG.push(seg(f,m,d)); const P=[]; let L=[-150,150];
  const slot=y=>{ const s=Math.floor(y/step+1e-6); return s>=0&&s<slots?s:-1 };
  for(let m=1;m<M;m++){ const s=SG[m]; if(!s) continue; const sh=vd*(m-16); for(const [B,g] of HS?[[HS,2],[HB,0]]:[[HB,0]]){ const c=bars(B,s,-x0,[]),got=[]; if(!c.length) continue; for(let i=0;i<c.length;i+=2) take(L,c[i]+sh,c[i+1]+sh,got); if(got.length&&m>=HIT0&&m<=LEN&&f[m][3]){ const z=slot((s.p[1]+s.q[1])/2); if(z>=0) P.push({g,z,got,n:size(got)}) } } }
  // every press frame: which distances reflect
  const R=[],BC=new Map(),last=Math.min(PRESS,M-1); for(let m=1;m<=last;m++){ if(!SG[m]&&!SG[m+1]&&!SG[m+2]) continue; const off=ref-vd*(m-16),C=[]; for(let j=0;j<3;j++){ const s=SG[m+j]; C.push(s?{s}:null) }
    // can the largest reflecting bubble reach it at all?
    let any=false; for(let j=0;j<3;j++) if(C[j]&&C[j].s.refl){ const s=C[j].s,g=F[j].c[1],b=16+s.r; if(Math.min(s.p[1],s.q[1])<g+b&&Math.max(s.p[1],s.q[1])>g-b) any=true } if(!any) continue;
    const l=[-150,150]; for(let q=-16;q<0;q++){ const s=SG[m+q]; if(!s) continue; const t=T[k+q]; if(!t) continue; const u=q>=-3?t:T[Math.max(0,k-4)],kk=q>=-3?(m+q)*8-q:(m+q)*8+7; let c=BC.get(kk); if(!c){ c=uni(bars(shapes(S,u),s,-u.x,[])); BC.set(kk,c) } for(let i=0;i<c.length;i+=2) take(l,c[i]+t.x-off,c[i+1]+t.x-off) } if(!l.length) continue;
    for(let j=0;j<3;j++) if(C[j]){ const s=C[j].s; C[j].b=uni(bars(F[j].H,s,-off,[])); C[j].g=F[j].m?A.need(F[j].c,F[j].c,F[j].m,s.p,s.q,s.r,top)||NONE:null }
    const r=Q.map(q=>{ const got=[]; if(!q.ok) return got; const z=l.slice(); for(let j=0;j<=q.last;j++){ const c=C[j],g=F[j],p=q[j]; if(p.broke) break; if(!c) continue; const a=p.s*g.k; if(c.g){ if(p.refl&&c.s.refl){ const w=A.reach(c.g,.75*p.s); for(let i=0;i<w.length;i+=2) take(z,w[i]-off,w[i+1]-off,got) } if(p.sh){ const w=A.reach(c.g,p.s); for(let i=0;i<w.length;i+=2) take(z,w[i]-off,w[i+1]-off) } for(let i=0;i<c.b.length;i+=2) take(z,c.b[i],c.b[i+1]); continue } if(p.refl&&c.s.refl){ const w=sweep(g.c,g.c,.75*a,c.s.p,c.s.q,c.s.r); if(w) take(z,w[0]-off,w[1]-off,got) } if(p.sh){ const w=sweep(g.c,g.c,a,c.s.p,c.s.q,c.s.r); if(w) take(z,w[0]-off,w[1]-off) } for(let i=0;i<c.b.length;i+=2) take(z,c.b[i],c.b[i+1]) } return got }); R.push([m,r]) }
  // near misses: named by the first frame a full-shield ZPS works on
  const z=L.slice(); for(const [m,r] of R){ const g=r[zi],got=[]; for(let i=0;i<g.length;i+=2) take(z,g[i],g[i+1],got); if(got.length&&m>=NEAR0&&m<=NEAR1){ const y=slot((SG[m]||SG[m+1]).q[1]); if(y>=0) P.push({g:1,z:y,got,n:size(got)}) } }
  for(const p of P){ if(p.n<.01) continue; const o=base+((p.g*slots)+p.z)*wd; out[o]+=wt*p.n; const g=p.got,a=g[0],b=g[g.length-1]; for(const [,r] of R) for(let q=0;q<n;q++){ const w=r[q]; for(let i=0;i<w.length;i+=2){ if(w[i]>=b&&g.length===2||w[i+1]<=a&&g.length===2) continue; for(let j=0;j<g.length;j+=2){ const x=w[i]>g[j]?w[i]:g[j],y=w[i+1]<g[j+1]?w[i+1]:g[j+1]; if(y>x) out[o+1+q]+=wt*(y-x) } } } }
  return P.length }
// rows: {f, kind index, dmg, wt}. Heights in slots of `step` from 0 to top, each of the 4 poses is moved in steps of `dstep`, a quarter step apart from each other. Returns kinds x 3 x slots x (1 + ways)
async function flights(c,post,rows,ways,zi,nk,step,top,dstep,only){ const S=await load(c),all=G.GRID.POST[post](S),slots=Math.round(top/step),wd=ways.length+1,out=new Float64Array(nk*3*slots*wd); let placed=0;
  rows.forEach((q,i)=>{ if(only&&!only.includes(i)) return; const dm=q.dmg||3,Q=ways.map(([t,h])=>{ const k=t+h+'|'+dm; return (S.QQ||(S.QQ={}))[k]||(S.QQ[k]=W.press(S,t,h,dm)) }),f=q.x||(q.x=extend(q.f)); let a=1e9,b=-1e9; for(let m=5;m<=LEN;m++) if(f[m]){ a=Math.min(a,f[m][1]); b=Math.max(b,f[m][1]) }
    const j0=Math.ceil(-b/dstep),j1=Math.floor((top-a)/dstep),sh=((i*.754878)%1)*dstep; const E=poses(S,all,i); E.forEach((e,p)=>{ for(let j=j0;j<=j1;j++){ placed++; flight(S,e,f,(j+p/E.length)*dstep+sh,Q,zi,out,q.k*3*slots*wd,slots,step,q.wt||1) } }) }); G.PLACED=placed; return Float32Array.from(out) }
G.COVER={sweep,lasers,laser,flights,flight,extend,LINES,HEAD,uni,inside,size,minus,both,poses,load};
})(self);

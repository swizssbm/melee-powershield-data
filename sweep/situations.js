// turns a moment recorded in a replay into the same moment for any character: what they were doing, how far into it, how fast, stick and facing
(function(G){'use strict'; const W=G.SW,{f}=G.PSE,L=(S,id)=>{ S.R.has(id); return S.Ch.A[id]?S.Ch.A[id].frames:0 }; const memo=(S,k,fn)=>{ const M=S.memo||(S.memo=new Map()); let v=M.get(k); if(!v) M.set(k,v=fn()); return v };
const near=(T,ks,fr,len)=>{ let b=ks[0],d=1e9; for(const k of ks){ const p=T[k-1]?T[k-1].fr:0; let e=Math.abs(p-fr); if(len) e=Math.min(e,len-e); if(e<d){ d=e; b=k } } return b };
// after an animation with landing lag ends, the first standing frame still shows most of it
function after(S,id,face,gv){ const p=new W.Play(S,face); if(!S.R.has(id)) id=36; const n=S.Ch.A[id].frames; p.act=43; p.gv=gv; p.set(id,Math.max(0,n-14)); p.emit(); const slow=()=>{ const v=Math.abs(p.gv),fr=v>S.Ch.walkMax?f(S.Ch.fric*S.Ch.pcd(0x6C)):S.Ch.fric; p.gv=v<=fr?0:f(p.gv-Math.sign(p.gv)*fr); p.x=f(p.x+p.gv) }; while(!p.over()){ p.next(); slow(); p.emit() } p.next(); p.act=14; p.go(2,0); slow(); p.emit(); return {T:p.T,key:p.T.length-1} }
// q: {s state, id animation, fr frame, face (-1 = facing the projectile), w = speed as a share of top speed (walk or dash), sx, sy stick, psx}. own = same character as in the replay
function state(S,q){ const Ch=S.Ch,sg=Math.sign(q.w)||q.face,b=x=>Math.round(x*20)/20; let o={sx:q.sx,sy:q.sy},r;
  if(q.s===14){ const id=q.id>=2&&q.id<=5&&S.R.has(q.id)?q.id:2; r=memo(S,'i'+id+q.face,()=>W.idle(S,id,q.face)); const n=r.keys.length; return {T:r.T,key:r.keys[(Math.floor(q.fr)+1)%n],o} }
  if(q.s>=39&&q.s<=41){ r=memo(S,'c'+q.face,()=>W.crouch(S,q.face)); if(q.s===39) return {T:r.T,key:q.fr>=7?r.keys[0]:r.down[Math.min(r.down.length-1,Math.max(0,Math.floor(q.fr)-1))],o}; if(q.s===40) return {T:r.T,key:r.keys[(Math.floor(q.fr)+1)%r.keys.length],o}; return {T:r.T,key:r.up[Math.min(r.up.length-1,Math.max(0,Math.floor(q.fr)))],o} }
  if(q.s>=15&&q.s<=17){ const v=Math.min(1,Math.max(.2,b(Math.abs(q.w)))),t=q.s-15; r=memo(S,'w'+[q.face,v,t],()=>W.walk(S,q.face,v,t)); return {T:r.T,key:near(r.T,r.keys,q.fr*L(S,7+t)/(q.len||L(S,7+t)),L(S,7+t)),o} }
  if(q.s===21){ const v0=Math.min(1,Math.max(.8,b(Math.abs(q.w)))),dd=q.dn!==undefined&&q.dn<30?memo(S,'d'+[q.face,v0],()=>W.dash(S,q.face,v0)):null; /* the first frames of a run still blend out of the dash */ if(dd&&q.dn<=dd.run+9) return {T:dd.T,key:near(dd.T,W.range(dd.d0+dd.run,Math.min(dd.T.length,dd.d0+dd.run+11)),q.fr),o};
    const v=Math.min(1,Math.max(.6,b(Math.abs(q.w)))); r=memo(S,'r'+[q.face,v],()=>W.run(S,q.face,v)); return {T:r.T,key:near(r.T,r.keys,q.fr*L(S,13)/(q.len||L(S,13)),L(S,13)),o} }
  if(q.s===20){ const v=Math.min(1,Math.max(.8,b(Math.abs(q.psx)||1))); r=memo(S,'d'+[q.face,v],()=>W.dash(S,q.face,v)); return {T:r.T,key:Math.min(r.T.length-1,r.d0+Math.max(1,Math.round(q.fr))),o,dash:Math.round(q.fr)} }
  if(q.s===18){ const flip=Math.round(Ch.F(0x194))+1,c=Math.round(q.fr),smash=c<=flip&&Math.sign(q.psx)===q.face&&Math.abs(q.psx)>=.8,f0=smash||c>flip?-q.face:q.face; r=memo(S,'t'+f0,()=>W.turn(S,f0)); const key=r.keys[Math.min(r.keys.length-1,Math.max(0,c-1))]; return {T:r.T,key,o:{...o,face:smash?q.face:undefined}} }
  if(q.s===42){ const g=b(q.w)*Ch.walkMax; r=memo(S,'l'+[q.face,b(q.w)],()=>W.landing(S,q.face,g)); if(q.fr+1>=L(S,35)) { const a=memo(S,'e35'+q.face,()=>after(S,35,q.face,0)); return {...a,o} } return {T:r.T,key:near(r.T,r.keys,q.fr),o} }
  const id=q.s===43?36:q.s>=70&&q.s<=74?q.id:0; if(id){ const a=memo(S,'a'+[id,q.face,b(q.w)],()=>after(S,id,q.face,b(q.w)*Ch.walkMax)); return {...a,o} }
  r=memo(S,'i2'+q.face,()=>W.idle(S,2,q.face)); return {T:r.T,key:r.keys[0],o,other:true} }
G.SIT={state,after};
})(self);

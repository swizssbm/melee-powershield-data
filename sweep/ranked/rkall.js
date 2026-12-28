// one pass over ranked games: everything the later steps need, so that no game has to be read twice. Needs P1, P2, P3 (press.js, press2.js, press3.js), RKZ, grabAll, grab2, HIST and WHEN.
// Every collector asks for the same games and the same attempts, so both are kept until the batch is done
{ const G0=SLP.Game,A0=SLP.attempts,ab=Blob.prototype.arrayBuffer; window.GC=new Map(); File.prototype.arrayBuffer=function(){ window.CUR=this.name; return GC.has(this.name)?Promise.resolve(null):ab.call(this) };
  SLP.Game=function(b){ let g=GC.get(CUR); if(!g){ g=new G0(b); g.fname=CUR; GC.set(CUR,g) } return g }; SLP.attempts=g=>g.AT||(g.AT=A0(g)) }
window.RKALL=async()=>{ GC.clear(); window.LA&&LA.clear(); const T=[performance.now()],lap=()=>T.push(performance.now()),TY=['hit','blocked','bounced','reflected'];
  const [games,pr]=JSON.parse(await P1()); lap(); const tx=JSON.parse(await P2())[1],ts=JSON.parse(await P3())[1]; lap();
  // buttons 8 frames before to 8 after, for presses close enough in time to be scored
  const bt=[]; for(const r of pr){ const [f,i,n]=r,t=r[24]===null?r[12]:r[24]; if(!(r[6]===1&&t>=-1.5&&t<16)) continue; const g=GC.get(f),o=[]; for(let u=n-8;u<=n+8;u++) o.push(g.pre[i]&&g.pre[i][u]?[g.btn(i,u),Math.round(g.trig(i,u)*140),g.raw(i,u)]:0); bt.push([f,i,n,o]) }
  const z=JSON.parse(await RKZ()); lap(); let gone=0; const want={}; for(const [f,g] of GC){ want[f]=[]; if(g.swapped) continue; for(const a of SLP.attempts(g)){ const e=PSO.late(g,a); if(e){ a.real=e; a.gone=true; gone++ } if(TY.includes(a.real.type)) want[f].push(a.n+'|'+a.char) } }
  // only presses with a known projectile from here on
  for(const g of GC.values()) if(!g.swapped) g.AT=SLP.attempts(g).filter(a=>TY.includes(a.real.type)&&a.real.t);
  const ga=JSON.parse(await grabAll()).filter(r=>r.length>10),fly=JSON.parse(await grab2()); lap(); const h=JSON.parse(await HIST(want,70)); lap(); const w=JSON.parse(await WHEN(want,-10,14)); lap(); const mod=[...GC].filter(([f,g])=>g.swapped).map(([f])=>f); GC.clear();
  return JSON.stringify({games,pr,tx,ts,bt,z,ga,fly,h,w,gone,mod,ms:T.slice(1).map((t,k)=>Math.round(t-T[k]))}) };1

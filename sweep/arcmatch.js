// the match-weighted table for everything that is not Falco's laser: every real approach, played out by every character with every technique
(function(G){'use strict'; const W=G.SW,TT=['digital','zps',...G.MATCH.ADT.map(v=>'adt'+v)];
async function arcs(c,rows){ const S=G.SS&&G.SS[c]||((G.SS||(G.SS={}))[c]=await W.load(c)); S.place(0); const out=new Float32Array(rows.length*TT.length); rows.forEach((q,i)=>{ const z=G.SIT.state(S,q),k=Math.round(Math.max(1,q.hp)*2)/2,d=q.dmg||3,Q=S['A'+k+'|'+d]||(S['A'+k+'|'+d]=TT.map(t=>W.press(S,t,k,d))); const r=G.ARC.real(S,z,q.f,Q,16,0); r.forEach((v,t)=>out[i*TT.length+t]=v) }); return out }
// every part of the body and shield: each real flight moved to every distance where it would hit, by the height it hits at.
// Returns [flight, height, sideways speed, vertical speed, share of distances, ...working frames per way of pressing]
const ST=['digital','zps','adt49','adt94'],SH=[60,50,40,30,20,10];
async function slides(c,post,rows){ const S=G.SS&&G.SS[c]||((G.SS||(G.SS={}))[c]=await W.load(c)); S.place(0); const all=G.GRID.POST[post](S),n=all.length,pick=(n<=4?all:[0,1,2,3].map(i=>all[Math.floor((i+.5)*n/4)])),o=[]; rows.forEach((q,i)=>{ const dm=q.dmg||3,Q=S['S'+dm]||(S['S'+dm]=ST.flatMap(t=>SH.map(h=>W.press(S,t,h,dm)))); for(const e of pick) for(const p of G.ARC.slide(S,e,q.f,Q,16)) if(p.n>.05) o.push([i,p.y,p.vx,p.vy,p.n,...p.w.map(v=>v/p.n)]) }); return Float32Array.from(o.flat()) }
G.ARCS={arcs,TT,slides,ST,SH};
})(self);

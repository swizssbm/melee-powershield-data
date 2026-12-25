// the match-weighted table: every real situation from the replays, played out by every character with every technique
(function(G){'use strict'; const W=G.SW; const ADT=[43,49,55,61,67,73,79,85,91,94,100,107,114,121,128,134,140];
// Fox's laser: the same kind of beam, 7 units a frame, three hitboxes instead of four
const FOXB=k=>{ const O=W.LASER.off,z=n=>k===undefined?3:Math.min(3,Math.max(0,k+n)*7/11.25); return {n:3,v:7,r:1.1718,dmg:3,live:n=>k===undefined||k+n>=1,off:(n,h)=>k!==undefined&&k+n<1?O[h]*z(1-k)-7*(1-k-n):O[h]*z(n)} };
// rows: situations against a level laser. from = how far in front of the defender it was fired
async function match(c,rows,fox){ const v=fox?7:5,mk=fox?FOXB:W.beam; const S=G.SS&&G.SS[c]||((G.SS||(G.SS={}))[c]=await W.load(c)); S.place(0); const T=['digital','zps',...ADT.map(v=>'adt'+v)],out=new Float32Array(rows.length*T.length); rows.forEach((q,i)=>{ const z=G.SIT.state(S,q),F=W.frames(S,z.T,z.key,z.o),age=Math.max(1,Math.round((-9-q.from)/v+1)),P=mk(age<9?age:undefined),hp=Math.max(1,q.hp),k=Math.round(hp*2)/2,Q=S['Q'+k]||(S['Q'+k]=T.map(t=>W.press(S,t,k))),y=Math.round(q.y*1e4)/1e4,L=W.before(S,z.T,z.key,y,P.r,P,!fox); if(!L.length) return; const U=F.map(g=>W.body(g.H,y,P.r,P.v)),rel=P.v-z.T[z.key-1].gv; Q.forEach((p,t)=>out[i*T.length+t]=W.reflect(L,F,U,p,y,P)/rel) }); return out }
// windows at every height, for a level laser of either kind. Returns posture x height x technique
async function heights(c,posts,hs,techs,hp,fox){ const S=G.SS&&G.SS[c]||((G.SS||(G.SS={}))[c]=await W.load(c)); S.place(0); const P=fox?FOXB():W.beam(),Q=techs.map(t=>W.press(S,t,hp)),n=Q.length,out=new Float32Array(posts.length*hs.length*n); posts.forEach((p,a)=>{ for(const e of G.GRID.POST[p](S)){ const fr=W.frames(S,e.T,e.key,e.o); hs.forEach((y,i)=>G.GRID.windows(S,e,y,P,Q,out,(a*hs.length+i)*n,e.w,fr)) } }); return out }
G.MATCH={match,ADT,FOXB,heights};
})(self);

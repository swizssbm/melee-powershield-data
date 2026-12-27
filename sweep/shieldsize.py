# where a normal shield sits on each character (standing, crouching, running) and how big it is at 60 and 30 health, for press3.js
import cdplib; from cdplib import *
cdplib.PAGE="file:///"+os.getcwd().replace("\\","/")+"/page.html"; C=sorted(json.load(open("attrs.json"))); O={}
try:
    w=start(); w.s.settimeout(100)
    for c in C: O[c]=json.loads(w.js("""(async()=>{ const S=await SW.load('%s'); S.place(0); const g=(T,k,o)=>{ const F=SW.frames(S,T,k,o)[0]; return [+F.c[0].toFixed(2),+F.c[1].toFixed(2),+F.k.toFixed(4)] }, s=h=>+S.shieldSeq('digital',false,h)[0].s.toFixed(4); const a=SW.idle(S,2,-1),b=SW.crouch(S,-1),r=SW.run(S,-1,1); const o=[g(a.T,a.keys[3],{sx:0,sy:0}),g(b.T,b.keys[0],{sx:0,sy:-1}),g(r.T,r.keys[2],{sx:-1,sy:0}),s(60),s(30)]; delete self.SS; return JSON.stringify(o) })()"""%c))
finally: end()
for c in O: O[c][2][0]=0 # a run: its position is not an offset
json.dump(O,open("shield_geo.json","w")); print({c:v for c,v in list(O.items())[:25]})

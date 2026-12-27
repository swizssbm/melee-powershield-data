# every character's animation lengths and ground speeds, for handing one character's recorded moves to another. usage: realkin.py <port> low -> kin.json
import cdplib; from cdplib import *
cdplib.PAGE="file:///"+os.getcwd().replace("\\","/")+"/page.html"
try:
    w=start(); w.s.settimeout(100); o=json.loads(w.js("(async()=>{ const o={}; for(const c of Object.keys(PSD.meta)){ if(c==='nana'||c==='yoshi') continue; try{ const S=await SW.load(c),len={}; for(let i=0;i<400;i++) if(S.R.has(i)) len[i]=S.Ch.A[i].frames; o[c]={len,kin:REAL.kin(S.Ch)} }catch(e){ o[c]=String(e) } } return JSON.stringify(o) })()")); json.dump(o,open("kin.json","w")); print(len(o),{c:(v if isinstance(v,str) else len(v["len"])) for c,v in o.items()}); print(o["fox"]["kin"])
finally: end()

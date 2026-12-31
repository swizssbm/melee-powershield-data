# the coverage code against the Dolphin run: somebody standing still 120 units from a Falco who jumps straight up
import sys; part,parts=int(sys.argv[2]),int(sys.argv[3]); import cdplib,csv; from cdplib import *
cdplib.PAGE="file:///"+os.getcwd().replace("\\","/")+"/page.html"; T=time.time(); CH=sorted({r["character"] for r in csv.DictReader(open(os.path.join(HOME,r"data\windows_corrected.csv"),encoding="utf-8"))}); slug=lambda c:{"Mr. Game & Watch":"mr_game_and_watch","Dr. Mario":"dr_mario"}.get(c,c.lower().replace(". ","_").replace(" & ","_and_").replace(" ","_"))
JS="""(async()=>{ const o={}; for(const c of %s){ const S=await SW.load(c); S.place(0); const len=S.Ch.A[2].frames,rows=Array.from({length:73},(_,k)=>[14,2,(k+len*3-69)%%len,0,0,0,-1,0,0,0,0,0,0]),X=[new Float32Array(49).fill(-45.359-PSD.meta[c].x),...[1,2,3].map(()=>new Float32Array(49).fill(NaN))],e=PSCOVER.cover(S,{m:{rows,stop:9,D:1,hp:60},X}); o[c]=[[...e.p.slice(0,196)],[...e.m.slice(0,196)],PSDRIFT.TIM.map(t=>[t.id,t.b,t.ff])] } return JSON.stringify(o) })()"""
try:
    w=start(); w.s.settimeout(100); D={}
    for c in CH[part::parts]: D[c]=json.loads(w.js(JS%json.dumps([slug(c)])))[slug(c)]; part or c!=CH[0] or print("defender x",w.js("PSD.meta.fox.x+' '+PSD.meta.bowser.x"))
    json.dump(D,open(f"dol_{part}.json","w")); print(part,len(D),round(time.time()-T),"s")
finally: end()

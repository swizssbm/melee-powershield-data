# usage: plans_run.py <port> <part> <parts> low. Every character with each of Falco's five jumps
import sys,time,json,os; import cdplib; from cdplib import *
cdplib.PAGE="file:///"+os.getcwd().replace("\\","/")+"/page.html"; mix=json.load(open("mix.json"))["mix"]; C="bowser captain_falcon donkey_kong dr_mario falco fox ganondorf ice_climbers jigglypuff kirby link luigi mario marth mewtwo mr_game_and_watch ness peach pichu pikachu roy samus sheik young_link zelda".split(); os.makedirs("out",exist_ok=True)
try:
    W=start(); W.s.settimeout(200); W.js(open("run.js",encoding="utf-8").read()+";1")
    for j,c in [(j,c) for j in range(5) for c in C][int(sys.argv[2])::int(sys.argv[3])]:
        f=f"out/{c}_{j}.json"
        if os.path.exists(f): continue
        r=json.loads(W.js("RUNPLANS(%s,%s,{jump:%d}).then(JSON.stringify)"%(json.dumps(c),json.dumps(mix),j))); json.dump(r,open(f,"w")); print(j,c,round(r["ms"]/1000),"s",len(r["out"]),flush=True)
finally: end()

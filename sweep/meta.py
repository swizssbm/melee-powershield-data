# who defended and who attacked in each real attempt: name, Elo on the day (tournament sets) or now (known codes), and how deep in a major
import json,re,os,pandas as pd,collections
Z=__import__("zlist").ZL(); P=json.load(open("ports.json")); E=json.load(open("elo.json",encoding="utf-8")); SLUG=['mario','fox','captain_falcon','donkey_kong','kirby','bowser','link','sheik','ness','peach','ice_climbers','nana','pikachu','samus','yoshi','jigglypuff','mewtwo','luigi','marth','zelda','young_link','dr_mario','falco','pichu','mr_game_and_watch','ganondorf','roy']
KNOWN={} # player code: (name, Elo)
KNOWN.update(json.load(open("known.json")) if os.path.exists("known.json") else {})
NAME=lambda c:c.replace("_"," ").replace("mr game and watch","mr. game & watch").replace("dr mario","dr. mario").lower()
# (tournament, how many players were left when the set was played). Only events Liquipedia lists as majors
MAJOR=json.load(open("major.json")) if os.path.exists("major.json") else {}
def setid(f): m=re.search(r"set-(\d+)",os.path.basename(Z[int(f[1:6])][0])); return m[1] if m else None
def look(src,f,port,char,own_char):
    """char, own_char: slugs of defender and attacker. Returns dict"""
    r=dict(dn=None,de=None,an=None,ae=None,set=None,stage=None)
    if src!="zip": return r
    s=setid(f); r["set"]=s
    if s and s in E:
        p=E[s]; has=lambda q,c:NAME(c) in [x.lower() for x in q["chars"]]
        c=[(a,b) for a,b in ((0,1),(1,0)) if has(p[a],char) and (own_char is None or has(p[b],own_char))]
        if len(c)!=1: c=[(a,b) for a,b in ((0,1),(1,0)) if has(p[a],char)]
        if len(c)!=1 and own_char: c=[(a,b) for a,b in ((0,1),(1,0)) if has(p[b],own_char)]
        if len(c)==1: a,b=c[0]; r.update(dn=p[a]["tag"],de=p[a]["elo"],an=p[b]["tag"],ae=p[b]["elo"])
        r["stage"]=MAJOR.get(s)
    else:
        q=P[str(int(f[1:6]))]; me=KNOWN.get(q.get(str(port),["",""])[0]); ot=[v for k,v in q.items() if k!=str(port)]; ot=KNOWN.get(ot[0][0]) if len(ot)==1 else None
        if me: r.update(dn=me[0],de=me[1])
        if ot: r.update(an=ot[0],ae=ot[1])
    return r
if __name__=="__main__":
    from sit import load
    d,_=load(); print([c for c in d.columns])
    R=json.load(open("match55.json")); n=collections.Counter(); A=json.load(open("arcrows.json"))
    # Falco rows need the port: find it from the attempt table
    k={(a,b):c for a,b,c in zip(d.file,d.n,d.i)}; m55=[look(r["src"],r["file"],k.get((r["file"],r["n"])),r["who"],"falco") for r in R]; mA=[look(r["src"],r["file"],r["port"],r["who"],SLUG[r["own"]] if 0<=r["own"]<27 else None) for r in A]
    json.dump([m55,mA],open("meta.json","w"))
    for nm,m,Q in (("falco",m55,R),("other",mA,A)):
        x=pd.DataFrame(m); print(nm,len(x),"tournament or known",x.de.notna().sum(),{t:(int((x.de>=t).sum()),int((x.ae>=t).sum()),int(((x.de>=t)&(x.ae>=t)).sum())) for t in (1800,2000,2200,2500,2700)}); x["who"]=[q["who"] for q in Q]; print(x[x.dn.isin(["Cody Schwab","Zain","Hungrybox"])].groupby(["dn","who"]).size().to_dict())

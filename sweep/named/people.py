# who played: one name per person. Cody Schwab's own folder has six accounts of his (every online game in it has exactly one of them, never two, and all six use the controller the same way)
import json,re
from meta import look,KNOWN
from sit import SL
CODY=(); # his player codes
G=json.load(open("games.json"))
fw=lambda s:"".join(chr(ord(c)-0xFEE0) if 0xFF01<=ord(c)<=0xFF5E else ("#" if c in "\u266f\uff03" else c) for c in s)
CH=json.load(open("../nw/charid.json"))
SAME={}; # tag in the tournament sets: player code
BACK={v:k for k,v in SAME.items()}
# more accounts that belong to somebody rated in the tournament sets: the same name, or a code that starts like the tag with the same character (match_elo.py). Rating = that person's latest set here
MORE={} # player code: tag
LAST={p["tag"]:p["elo"] for k,e in sorted(json.load(open("elo.json",encoding="utf-8")).items(),key=lambda x:int(x[0])) for p in e}; assert all(t in LAST for t in MORE.values())
KNOWN={**KNOWN,**{c:(t,LAST[t]) for c,t in MORE.items()}}; BACK.update(MORE)
def person(f,i,char,own):
    """name (Cody Schwab, a set page's tag, a known player, or a code), rating, bracket, set. char, own = this player's and the other one's character as slugs"""
    h=G[f]
    if f[:3]=="cs_":
        c=fw((h["codes"] or ["",""])[h["ports"].index(i)])
        if c in CODY: return "Cody Schwab",KNOWN[CODY[0]][1],None,None
        return (BACK.get(c) or c or f"{f}|{i}"),KNOWN.get(c,(None,None))[1],None,None
    m=look("zip",f,i,char,own); return m["dn"] or f"{f}|{i}",m["de"],m["stage"],m["set"]

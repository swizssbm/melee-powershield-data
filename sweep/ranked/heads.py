# reads each replay's start block: version, players, names, stage, seed, length. usage: heads.py ranked <folder> <out> | ours <out>
import sys,os,json,struct,time,zipfile,collections,concurrent.futures as cf
def head(b,size):
    k=b.find(b"raw[$U#l")+12; s=k+1+b[k+1]
    if k<12 or b[k]!=0x35 or b[s]!=0x36: return None
    V=".".join(map(str,b[s+1:s+4])); ty=[b[s+0x66+0x24*p] for p in range(4)]; P=[p for p in range(4) if ty[p]!=3]
    sj=lambda o,n: b[o:o+n].split(b"\0")[0].decode("shift_jis","replace")
    seed=struct.unpack(">I",b[s+0x13D:s+0x141])[0]; new=tuple(b[s+1:s+4])>=(3,9,0)
    return dict(v=V,ty=ty,ports=P,ch=[b[s+0x65+0x24*p] for p in P],col=[b[s+0x68+0x24*p] for p in P],stage=struct.unpack(">H",b[s+0x13:s+0x15])[0],seed=seed,ucf=[b[s+0x141+8*p:s+0x149+8*p].hex() for p in P],pal=b[s+0x1A1],names=[sj(s+0x1A5+0x1F*p,31) for p in P] if new else None,codes=[sj(s+0x221+0xA*p,10) for p in P] if new else None,mid=sj(s+0x2BE,51) if tuple(b[s+1:s+4])>=(3,14,0) else None,size=size)
def one(p):
    try:
        with open(p,"rb") as f: return os.path.basename(p),head(f.read(2200),os.path.getsize(p))
    except Exception as e: return os.path.basename(p),None
if __name__=="__main__":
    T=time.time()
    if sys.argv[1]=="ranked":
        d=sys.argv[2]; F=[os.path.join(d,x) for x in os.listdir(d)]
        with cf.ThreadPoolExecutor(8) as ex: H=dict(ex.map(one,F))
        json.dump(H,open(sys.argv[3],"w"))
        ok=[h for h in H.values() if h]; C=collections.Counter; print(len(H),"files, unreadable",len(H)-len(ok),"sec",round(time.time()-T))
        print("versions",C(h["v"] for h in ok).most_common(12)); print("players",C(len(h["ports"]) for h in ok),"types",C(tuple(h["ty"]) for h in ok).most_common(4)); print("names",C(n for h in ok for n in (h["names"] or ["-"])).most_common(12)); print("codes",C(n for h in ok for n in (h["codes"] or ["-"])).most_common(4)); print("match ids",C((h["mid"] or "")[:14] for h in ok).most_common(5)); print("falco in",sum(20 in h["ch"] for h in ok)); print("stages",C(h["stage"] for h in ok).most_common(8)); print("ucf",C(u for h in ok for u in h["ucf"]).most_common(4),"pal",C(h["pal"] for h in ok)); k=C((h["seed"],tuple(h["ch"]),h["stage"]) for h in ok); print("same game twice inside",sum(v-1 for v in k.values()))
    else:
        sys.path.insert(0,"."); from zlist import ZL
        D=os.environ.get("PS_REPLAYS",".")+"\\"; H={}
        with cf.ThreadPoolExecutor(8) as ex:
            for r,(n,h) in zip(L:=json.load(open("ownfiles.json")),ex.map(one,[D+r.replace("/","\\") for r in L])): H["own|"+r]=h
        op={}
        for r in ZL():
            z=op.get(r[0]) or op.setdefault(r[0],zipfile.ZipFile(r[0])); H["zip|"+os.path.basename(r[0])+"|"+r[1]]=head(z.open(r[1]).read(2200),z.getinfo(r[1]).file_size)
        json.dump(H,open(sys.argv[2],"w")); print(len(H),"ours, unreadable",sum(h is None for h in H.values()),"sec",round(time.time()-T))

# unpacks one ranked archive into its own folder (only plain .slp files, flat names) and lists what is in it
import tarfile,sys,os,json,time,hashlib,re
src,dst,out=sys.argv[1:4]; T=time.time(); L=[]; odd=[]
with tarfile.open(src,"r|gz") as t:
    for m in t:
        n=os.path.basename(m.name)
        if not m.isfile() or not re.fullmatch(r"[\w.\- ]+\.slp",n) or m.size>60e6: odd.append(m.name[:100]) if not m.isdir() else 0; continue
        b=t.extractfile(m).read(); open(os.path.join(dst,n),"wb").write(b); L.append([n,len(b),hashlib.sha256(b).hexdigest()])
json.dump(L,open(out,"w")); print(len(L),"replays",round(sum(x[1] for x in L)/1e9,2),"GB unpacked; other entries",len(odd),odd[:5],"; same bytes twice",len(L)-len({x[2] for x in L}),"; seconds",round(time.time()-T)); print([x[0] for x in L[:4]])

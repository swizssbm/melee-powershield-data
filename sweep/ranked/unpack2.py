# unpacks one ranked archive into its own folder and lists everything in it. A game that is already unpacked from the other player's folder (same a-number) is listed but not written again
import tarfile,sys,os,json,time,hashlib,re,glob
src,root,name,out=sys.argv[1:5]; T=time.time(); L=[]; odd=[]; dst=os.path.join(root,name); os.makedirs(dst,exist_ok=True); num=name.rsplit("_",1)[1]; rank=name.split("_")[-2]; skip=0
def there(): return [d for d in glob.glob(os.path.join(root,f"*_{rank}_{num}")) if d!=dst]
with tarfile.open(src,"r|gz") as t:
    for m in t:
        n=os.path.basename(m.name)
        if not m.isfile() or not re.fullmatch(r"[\w.\- ]+\.slp",n) or m.size>60e6: odd.append(m.name[:100]) if not m.isdir() else 0; continue
        b=t.extractfile(m).read(); L.append([n,len(b),hashlib.sha256(b).hexdigest()])
        if any(os.path.exists(os.path.join(d,n)) for d in there()): skip+=1; continue
        with open(os.path.join(dst,n),"wb") as f: f.write(b)
json.dump(L,open(out+".tmp","w")); os.replace(out+".tmp",out); print(len(L),"replays",round(sum(x[1] for x in L)/1e9,2),"GB, already there",skip,"; other entries",len(odd),odd[:5],"; seconds",round(time.time()-T))

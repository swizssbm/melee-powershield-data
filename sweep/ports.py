# who was on which port, with their character, from each replay's own metadata
import json,sys,zipfile,re
part,parts=int(sys.argv[1]),int(sys.argv[2]); Z=__import__("zlist").ZL(); o={}; cur=None
for i,(z,n,*_) in enumerate(Z):
    if i%parts!=part: continue
    if cur is None or cur.filename!=z: cur=zipfile.ZipFile(z)
    b=cur.read(n); k=b.rfind(b"metadata"); t=b[k:] if k>=0 else b""
    c={}
    for m in re.finditer(rb"U\x01([0-3])\{(.*?)(?=U\x01[0-3]\{|$)",t,re.S):
        g=lambda key:(lambda x:m[2][x.end():x.end()+x[1][0]].decode("utf-8","replace") if x else "")(re.search(key+rb"SU(.)",m[2],re.S)); c[m[1].decode()]=[g(b"code"),g(b"netplay")]
    o[i]=c
json.dump(o,open(f"ports_{part}.json","w"))

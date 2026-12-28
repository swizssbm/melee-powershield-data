import struct,zlib,json,glob
def batches(name,part=None):
    for p in sorted(glob.glob(f"scan/{name}_{part or '[0-9]'}.bin")):
        b=open(p,"rb").read(); o=0
        while o+8<=len(b):
            k,n=struct.unpack("<II",b[o:o+8]); yield p,k,json.loads(zlib.decompress(b[o+8:o+8+n])); o+=8+n
def sides(name,r):
    """the ranks of a replay's two sides. The file's name has both ranks but not whose is whose, so it fills in a side without a name when both are the same or the other side is known"""
    p=[x.capitalize() for x in name.split("-")[:2]]; return [x or (p[0] if p[0]==p[1] else p[1-p.index(o)] if o in p else "") for x,o in zip(r,r[::-1])]

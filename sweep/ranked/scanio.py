import struct,zlib,json,glob
def batches(name,part=None):
    for p in sorted(glob.glob(f"scan/{name}_{part or '[0-9]'}.bin")):
        b=open(p,"rb").read(); o=0
        while o+8<=len(b):
            k,n=struct.unpack("<II",b[o:o+8]); yield p,k,json.loads(zlib.decompress(b[o+8:o+8+n])); o+=8+n

# makes the laser arrays once: shares, and working frames per group for the ways that matter. Small files, quick to read again
import numpy as np, json
from pack import C,PO,W1,W2,HEAD
P=np.zeros((25,8,47,20)); R=np.zeros((25,8,47,len(W1),4),"f2")
for i,c in enumerate(C):
    for j,p in enumerate(PO): a=np.load(f"las/{c}.{p}.real.npy"); P[i,j]=a[:,:HEAD]; R[i,j]=a[:,HEAD:].reshape(47,-1,4)
np.savez("las_real.npz",P=P.astype("f4"),R=R)
for nm in ("falco","fox"):
    P=np.zeros((25,8,300,20),"f4"); V=np.zeros((25,8,300,4,60,3),"f2")
    for i,c in enumerate(C):
        for j,p in enumerate(PO): a=np.load(f"las/{c}.{p}.{nm}.npy"); P[i,j]=a[:,:HEAD]; V[i,j]=a[:,HEAD:].reshape(300,4,60,4)[...,:3]
    np.savez(f"las_{nm}.npz",P=P,V=V); print(nm,"top height with anything",[round(.05+.1*int(np.flatnonzero(x.any((0,1)))[-1]),2) for x in (P[...,0]>0,P[...,1]>0)])
print("ok")

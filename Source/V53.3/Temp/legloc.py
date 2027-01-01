from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root.parent/'V53.2/Tools'),str(root/'Tools')]
sys.dont_write_bytecode=True
from core532 import *
rr.load(P)
sc=next(s for s in B.scenes if s['trial']=='R1');activate(sc,0)
ob=ids(sc)
import hits532 as hit
from mathutils.bvhtree import BVHTree
d=dict(np.load(U/'R1.npz'));labels=d['ids'][d['part']]
fil=np.load(U/'filmR1.npy',mmap_mode='r');tri=np.load(U/'trisR1.npy',mmap_mode='r')
for i in [0,140,150,160]:
 p=fil[i];f=tri[i]
 a,b=[f[labels[f[:,0]]==n]for n in ['0972','0959']]
 A,B=[BVHTree.FromPolygons((p*.001).tolist(),t.tolist(),all_triangles=True)for t in [a,b]]
 for j,k in A.overlap(B):print(i,a[j],b[k],fil[0,a[j]].mean(0).round(1), fil[0,b[k]].mean(0).round(1))

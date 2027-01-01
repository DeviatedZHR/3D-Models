from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root.parent/'V53.2/Tools'),str(root/'Tools')]
sys.dont_write_bytecode=True
from core532 import *
rr.load(P)
sc=next(s for s in B.scenes if s['trial']=='R1');activate(sc,0)
ob=ids(sc)
from mathutils.bvhtree import BVHTree
from mathutils import Vector
d=dict(np.load(U/'R1.npz'));labels=d['ids'][d['part']]
tri=np.load(U/'trisR1.npy',mmap_mode='r')
for i in [0,140,150,160]:
 p=np.load(root/f'Temp/legpose{i}.npy');f=tri[i]
 A=BVHTree.FromPolygons((p*.001).tolist(),f[labels[f[:,0]]=='0960'].tolist(),all_triangles=True)
 q=p[labels=='0966']*.001
 print(i)
 print(np.array([(b-x).length*1000*np.sign((b-x).dot(b-a)) for b in map(Vector,q) for x,n,t,c in [A.find_nearest(b)] for a in [Vector(p[labels=='0960'].mean(0)*.001)]]).round(2))
 print(np.array([(Vector(v)-x).normalized()[:] for v in q for x,n,t,c in [A.find_nearest(v)]])[::5].round(2))


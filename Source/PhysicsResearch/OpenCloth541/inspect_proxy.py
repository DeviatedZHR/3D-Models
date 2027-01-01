import numpy as np,sys,bpy
from pathlib import Path
from mathutils.bvhtree import BVHTree
T=Path(__file__).resolve().parent/'Temp'
def tree(v,f):return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
def hits(a,b,f=None):
 pairs=a.overlap(b)
 if f is None:return len(pairs)
 return len([(x,y)for x,y in pairs if x<y and not set(f[x])&set(f[y])])
def obj(k):
 d=np.load(T/('pr_'+k+'.npz'));return d['p'],d['f']
P={k:obj(k) for k in ['in','out','leg','cover']}
for fr in [0,37,130,140,150,155,158,160,165,171]:
 m={k:tree(v[fr],f)for k,(v,f) in P.items()}
 print(fr,'self',*[hits(m[k],m[k],P[k][1]) for k in ['in','out']],'cloth',hits(m['in'],m['out']),'body',*[hits(m[k],m[d])for k in ['in','out']for d in ['leg','cover']])

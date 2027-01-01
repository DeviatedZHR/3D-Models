from mathutils.bvhtree import BVHTree
from pathlib import Path
import numpy as np
d=np.load(Path(__file__).with_name('legtest.npz'))
p=d['p'];f=d['f'];k=int(d['old'])
b=BVHTree.FromPolygons((p*.001).tolist(),f.tolist(),all_triangles=True)
pairs=np.array([(i,j) for i,j in b.overlap(b) if i<j and not set(f[i]).intersection(f[j])],int).reshape(-1,2)
new=pairs[pairs[:,1]>=k]
print('SELF INTERSECTION PAIRS',len(pairs),'NEW',len(new))
for i,j in new[:8]:print(i,j,f[i],f[j],p[f[i]].mean(0).round(1),p[f[j]].mean(0).round(1))


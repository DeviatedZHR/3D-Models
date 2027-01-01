import bpy,numpy as np
from mathutils.bvhtree import BVHTree
from pathlib import Path
tmp=Path('D:/model/V53.1/Temp')
d=np.load(tmp.parent.parent/'V53/Temp/P3.npz');x=d['ids'][d['part']];p=d['v'][1,x=='0940']
for j in [13,25,37]:
 a=np.load(tmp/f'ease{j}.npz');q=a['q']*.001;f=a['t']
 b=BVHTree.FromPolygons(q.tolist(),f.tolist(),all_triangles=True)
 y=d['v'][d['frames'].tolist().index(j),x=='0943']*.001
 t=d['f'][x[d['f'][:,0]]=='0943']-np.flatnonzero(x=='0943')[0]
 v=BVHTree.FromPolygons(y.tolist(),t.tolist(),all_triangles=True)
 for k,h in b.overlap(v):
  if np.min(np.linalg.norm(q[f[k]][:,None]-y[t[h]],axis=2))<=2e-6:continue
  print(j,f[k],t[h],p[f[k]].round())
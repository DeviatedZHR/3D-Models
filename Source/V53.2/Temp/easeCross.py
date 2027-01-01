import bpy,numpy as np
from mathutils.bvhtree import BVHTree
from pathlib import Path
tmp=Path('D:/model/V53.2/Temp')
d=np.load(tmp.parent.parent/'V53.1/Temp/Q1.npz');p=d['v'][1,d['ids'][d['part']]=='0940']
for j in [13,25,37]:
 a=np.load(tmp/f'ease{j}.npz');q=a['q']*.001;f=a['t']
 b=BVHTree.FromPolygons(q.tolist(),f.tolist(),all_triangles=True)
 for k,h in b.overlap(b):
  if k>=h or set(f[k])&set(f[h]):continue
  if np.min(np.linalg.norm(q[f[k]][:,None]-q[f[h]],axis=2))<=2e-6:continue
  print(j,f[k],f[h],p[f[k]].mean(0).round(),p[f[h]].mean(0).round())

from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
for f in [0,13,25,37,85,130,140,150,160]:
 w=np.load(Path('Temp')/('sleeve%d.npz'%f))
 ns=['0937','0939','0972','0954','0940']
 tree=[BVHTree.FromPolygons(w[n].tolist(),w['f'+n].tolist(),all_triangles=True)for n in ns]
 v=w['0958'];t=w['f0958'].tolist()
 def calc(d):
  h=BVHTree.FromPolygons((v+d).tolist(),t,all_triangles=True)
  return np.array([len(h.overlap(g))for g in tree])
 print(f)
 for axis in [[0,-1,0],[.5,-1,0],[.5,-1,.6],[1,-.6,.6],[-.5,-1,0],[-1,-.5,0],[1,0,.5],[0,-.5,1],[0,-.5,-1]]:
  for t1 in range(0,55,2):
   d=np.array(axis)*t1
   y=calc(d)
   if not y.sum():
    dd=min(tree[0].find_nearest(x)[3]for x in v+d)
    print(d.round(2),round(dd,1),end=' ')
    break
 print()

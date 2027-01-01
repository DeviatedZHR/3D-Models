import numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
for f in [0,1,13,25,37,85,120,124,126,130,136,140,144,150,154,156,158,160]:
 w=np.load('Temp/sleeve%d.npz'%f)
 distances=[]
 for n in ['0937','0939','0940']:
  g=BVHTree.FromPolygons(w[n].tolist(),w['f'+n].tolist(),all_triangles=True)
  distances.append(round(min(g.find_nearest(x)[3]for x in w['0958']),2))
 print(f,distances)


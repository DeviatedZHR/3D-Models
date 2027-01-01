import numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
r=np.load('Temp/sleeve0.npz')
for f in [120,124,126,130,136,144,150,154,156,158]:
 w=np.load('Temp/sleeve%d.npz'%f)
 tree={n:BVHTree.FromPolygons(w[n].tolist(),w['f'+n].tolist(),all_triangles=True)for n in ('0938','0939','0972','0937','0958')}
 print(f,end=' ')
 if f in [130,150]:
  for n in ['0938','0939']:
   k=np.array(tree[n].overlap(tree['0972']))
   if len(k):
    v=np.unique(w['f'+n][k[:,0]]);print(n,v.tolist(),r[n][v].min(0).round(),r[n][v].max(0).round())
 t=w['f0958'].tolist();v=w['0958']
 for axis in [[0,-1,0],[1,-1,0],[.5,-1,.65],[0,-.5,1],[-1,-1,0]]:
  for step in range(0,25):
   d=step*np.array(axis)
   g=BVHTree.FromPolygons((v+d).tolist(),t,all_triangles=True)
   if not any(g.overlap(tree[n]) for n in ['0937','0939','0972']):print(step,round(min(tree['0937'].find_nearest(x)[3] for x in v+d),2),end=';');break
 print()


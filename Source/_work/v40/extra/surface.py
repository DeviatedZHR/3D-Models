from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
base=np.load(p/'lapbase.npz');X,N,M=base['X'],base['N'],base['M']
H=[];D=[]
def block(k1,k2):
 return np.vstack([base[f'F{i}']+N[i]-N[k1] for i in range(k1,k2)]).tolist()
for k in range(len(X)):
 if M[k,2,2,3]>.56:continue
 # Topmost available contact surface in a hip-relative XY lattice, with legs separately.
 xx,yy=np.meshgrid(np.arange(-300.,300.01,3.),np.arange(-245.,201.,3.))
 surf=[]
 for z,x,y in [(1,4,7),(2,2,4)]:
  tr=BVHTree.FromPolygons(X[k,N[x]:N[y]].tolist(),block(x,y),all_triangles=True)
  hg=np.array([t.z if (t:=tr.ray_cast(r,(0,0,-1),385)[0])is not None else 0. for r in np.c_[xx.ravel(),yy.ravel(),np.full(xx.size,745.)].tolist()]).reshape(xx.shape)
  surf.append(hg)
 H.append(surf);D.append(k)
np.savez_compressed(p/'surf.npz',H=H,D=D)
print('surface',D)

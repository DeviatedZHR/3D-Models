from pathlib import Path
import numpy as np,sys,runpy
from mathutils.bvhtree import BVHTree
from mathutils import Quaternion
p=Path(__file__).resolve().parent;w=p.parents[1]
a=np.load(p/'lapbase.npz');N=a['N'];X=a['X'];M=a['M']
query=np.load(p/'H_state.npz');mask=np.load(w/'v396/palm/zone_ref.npy')
T,Y,B=query['T'],query['X'],query['M']
ops=runpy.run_path(str(w/'v396/palm/solve.py'))
cast=ops['cast'];ss=ops['ss'];up=np.array([0.,0.,1.]);Q=np.load(p/'H.npz')['q']
faces=[a['F'+str(i)] for i in range(7)];S=np.vstack([faces[i]+N[i]-N[2] for i in range(2,7)]).tolist()
for j,t in enumerate(T):
 k=t-911;tr=BVHTree.FromPolygons(X[k,N[2]:].tolist(),S,all_triangles=True)
 for h in [0,1]:
  rot=B[k,h,:3,:3];W=B[k,h,:3,3]*1000;H=Y[j,h]
  y=(H-W)@rot[:,1]
  zi=np.flatnonzero(y>-12)
  K=H[zi];z=mask[h,zi]
  d=-cast(K,tr,up,130.)
  if h==0:print(t,h,'gap min',round(d.min(),2),'at',round(y[zi[d.argmin()]],2),'zone',z[d.argmin()],'xyz',K[d.argmin()].round(1),'pad',np.round([d[z==i].min()for i in (0,1,6)],2),flush=True)


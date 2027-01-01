from pathlib import Path
import numpy as np,json,runpy
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
frozen=p.parents[1]/'v396'/'palm'
base=np.load(p/'lapbase.npz');X,N,M=base['X'],base['N'],base['M']
F=np.vstack([base[f'F{i}']+N[i]-N[2] for i in range(2,7)]).tolist()
zones=np.load(frozen/'zone_ref.npy')
ops=runpy.run_path(str(frozen/'solve.py'))
cast=ops['cast'];unit=ops['unit'];ss=ops['ss'];up=np.array([0.,0.,1.])
for k in [26,34,36,39,41,44,45,46,47,48,49,50,51,52,53]:
 tr=BVHTree.FromPolygons(X[k,N[2]:].tolist(),F,all_triangles=True)
 print(k+911,'hip',np.round(M[k,2,:3,3]*1000).astype(int))
 for i,h in enumerate('LR'):
  w=M[k,i,:3,3]*1000;V=X[k,N[i]:N[i+1]];m=M[k,i,:3,:3];u=(V-w)@m[:,1]
  seg=(u>=-4);z=zones[i];g=-cast(V,tr,up,120)
  if k==53:print(np.round(m,2))
  print(h,'pos',np.round(w).astype(int),'hand',np.round(m[:,1],2),'down',round(m[2,0]*(1-2*i),2),'gap min',round(g[seg].min(),2),'ax_min',round(u[seg][g[seg].argmin()],1),'gapPad',np.round([g[z==n].min()for n in range(7)],1))


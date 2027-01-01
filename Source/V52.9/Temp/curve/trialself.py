from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from test import *
import trial2 as c
load();sc=setup('AR2');b=test.meshdata(sc);c.apply(sc,3);u=test.meshdata(sc)
for n in ['0937','0940']:
 for level,m in enumerate([b,u]):
  v,f=m[n];v=v*[1000,-1000,1000];g=v[f];h=g.mean(1)
  mask=(abs(h[:,0])<100)&(h[:,2]>1230)&(h[:,2]<1390)&(h[:,1]>20)
  ix=np.flatnonzero(mask)
  t=BVHTree.FromPolygons(v.tolist(),f[mask].tolist(),all_triangles=True)
  pairs=np.array(t.overlap(t),dtype=int).reshape(-1,2);i,j=ix[pairs[pairs[:,0]<pairs[:,1]]].T
  d=np.linalg.norm(g[i,:,None,:]-g[j,None,:,:],axis=3).min((1,2))
  print(n,level,'count',len(i),'non-coincident',(d>.002).sum(),flush=True)
  for ia,ja in zip(i[d>.002],j[d>.002]):
   m0=b[n][0]*[1000,-1000,1000]
   dist=np.linalg.norm(m0[f[ia],None,:]-m0[f[ja]][None,:,:],axis=2).min()
   print(ia,ja,'oldmind',round(dist,4),'pos',h[ia].round(2),'vertex',f[ia],f[ja],flush=True)


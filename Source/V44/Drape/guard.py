import os,sys,importlib.util as l
import numpy as np
# Raw Open3D CPU kernel, no visualizer dependency.
if sys.platform=='win32':
 p=l.find_spec('open3d').submodule_search_locations[0];dll=os.add_dll_directory(p)
 sys.path.insert(0,p+'/cpu');import pybind as o
else:
 import open3d as o
def protect(pos,delta,body,tris,margin):
 out=np.ones(delta.shape[:2],np.float32)
 for i,d in enumerate(delta):
  ok=(np.linalg.norm(d,axis=-1)>.0001)&(pos[i,:,2]<1.095)
  if not np.any(ok):continue
  p=pos[i,ok].astype('f'); v=d[ok].astype('f')
  rc=o.t.geometry.RaycastingScene(nthreads=1)
  rc.add_triangles(o.core.Tensor(body[i]),o.core.Tensor(tris))
  length=np.linalg.norm(v,axis=-1)
  r=rc.cast_rays(o.core.Tensor(np.column_stack((p,v))),nthreads=1)
  hit=r['t_hit'].numpy()
  direct=np.maximum(np.abs((r['primitive_normals'].numpy()*v).sum(axis=1)),length*.48)
  lim=(hit-margin[ok]/direct).clip(0,1)
  q=p+v
  dd=rc.compute_closest_points(o.core.Tensor(q),nthreads=1)['points'].numpy()
  dist=np.linalg.norm(q-dd,axis=-1)
  near=(dist<margin[ok])&(lim>=1.)&(((q-dd)*v).sum(1)<0)
  lim[near]=np.minimum(lim[near],(1-(margin[ok][near]-dist[near])/length[near]).clip(0,1))
  out[i,ok]=lim
 return out

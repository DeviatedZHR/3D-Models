"""Front projection of displacements on the initial evaluated surface of each layer."""
import sys,base64
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig import *
from check import meshdata
from mathutils.bvhtree import BVHTree
load(dst)
layers=['0972','Dress','0940','0937']
cases={s['trial']:s for s in B.scenes}
meshes={}
for k in ('RP1','RP2','RP3'):
 meshes[k]={n:m for n,m in meshdata(cases[k]).items() if n in layers}
out=dict(sha256=sha(dst),width=220,height=158,xmin=-110,zmax=1392,pitch=1,case={})
for a,b in [('RP1','RP2'),('RP2','RP3')]:
 rows=[];out['case'][a+'-'+b]=rows
 for n in layers:
  v,f=meshes[a][n];q,g=meshes[b][n]
  assert v.shape==q.shape
  v=v*[1000,-1000,1000];q=q*[1000,-1000,1000]
  delta=q-v
  sel=(v[:,1]>0)&(np.abs(v[:,0])<110)&(v[:,2]<1392)&(v[:,2]>1234)
  dd=np.linalg.norm(delta[sel],axis=1)
  tree=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
  loc=[];ids=[];grid=[]
  for j in range(158):
   for i in range(220):
    hit,_,idx,_=tree.ray_cast((i-109.5,400,1391.5-j),(0,-1,0),400)
    if hit is None:continue
    grid.append(j*220+i);ids.append(idx);loc.append(hit[:])
  tri=f[ids];r,s,t=v[tri].transpose(1,0,2)
  u=s-r;w=t-r;p=np.array(loc)-r
  dot=lambda x,y:(x*y).sum(axis=1)
  A=dot(u,u);B1=dot(u,w);C1=dot(w,w);E=dot(p,u);F=dot(p,w)
  det=np.maximum(A*C1-B1*B1,1.e-19)
  i=(E*C1-F*B1)/det;j=(F*A-E*B1)/det
  d=np.linalg.norm((delta[tri]*np.array([1-i-j,i,j]).T[:,:,None]).sum(axis=1),axis=1)
  heat=np.full(158*220,255,'uint8');heat[grid]=np.clip(np.rint(d*50),0,254).astype('uint8')
  rows.append(dict(name=n,peak=round(float(dd.max()),3),values=base64.b64encode(heat).decode()))
  print(a,b,n,float(dd.max()),float(d.max()))
out['method']='F1 relaxed. Maximum 3D displacement at evaluated vertices inside the front window. Project each layer separately along +Y in Blender. Interpolate displacement on the starting triangle. 0.02 mm steps. 255 = empty.'
dump(D/'Audit/delta.json',out)

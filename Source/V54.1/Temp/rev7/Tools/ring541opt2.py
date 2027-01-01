from ring541math import *
import open3d as od
from scipy.optimize import minimize
from scipy.ndimage import map_coordinates
def scene(w):
 t=od.t.geometry.RaycastingScene(nthreads=2);t.add_triangles(od.core.Tensor.from_numpy(w.astype('f')),od.core.Tensor.from_numpy(F.astype('uint32')));return t
def sdf(t,pts):
 u=t.compute_closest_points(od.core.Tensor.from_numpy(np.ascontiguousarray(pts,'f')),nthreads=3)
 return ((pts-u['points'].numpy())*u['primitive_normals'].numpy()).sum(-1)
def grid():
 cc=np.array([-293.,-55.,844.]);step=.33;nn=np.array([36,36,28])
 grid=np.mgrid[-36:37,-36:37,-28:29].reshape(3,-1).T*step+cc
 val=np.inf
 for i in [171,37,130,150,160,50,10,80]:
  x=sdf(scene(V[i]),grid).reshape(2*nn+1);val=np.minimum(x,val)
 return cc,step,nn,val
if __name__=='__main__':
 cc,step,nn,val=grid()
 tri=r[rf];pts=np.vstack([r,tri.mean(1),((tri+np.roll(tri,1,1))*.5).reshape(-1,3)])
 from scipy.spatial import cKDTree
 pts=pts[np.unique(np.round(pts*3),axis=0,return_index=True)[1]]
 def obj(x,final=False):
  s=transform(pts,x)
  v=map_coordinates(val,((s-cc)/step+nn).T,order=1,mode='constant',cval=-.1)
  cen=x[:3];tilt=x[5:7];scale=x[3:5]
  vreg=np.sum((scale-1.)**2)*4+20*(scale[0]-scale[1])**2+2*np.sum((tilt-[.27,-.04])**2)+.1*np.sum((cen-[-292.6,-55.2,844.5])**2)+.03*x[-1]**2
  penalty=np.minimum(v-.21,0)
  if final:print('result',x,'curve',np.percentile(v,[0,5,50,95,100]),flush=True)
  return 12*(penalty**2).sum()+vreg+.45*(v**2).mean()
 x0=np.array([-292.69131,-55.52389,844.38149,1.04,1.04,.337187,-.006165,0.])
 obj(x0,True)
 bounds=[(x0[i],x0[i]) for i in range(3)]+[(.96,1.12),(.96,1.12),(.331,.340),(-.009,-.003),(-.12,.12)]
 res=minimize(obj,x0,method='L-BFGS-B',bounds=bounds,options={'maxiter':120,'ftol':1.e-10})
 obj(res.x,True)
 for i in [171,37,130,160]:
  ts=scene(V[i]);print(i,np.percentile(sdf(ts,transform(pts,res.x)),[0,1,50,95,100]),flush=True)
 A,c,n=mat(res.x)
 np.savez(T/'ring541sol2.npz',A=A,c=c,n=n,q=res.x,origin=R0)

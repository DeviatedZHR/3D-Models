from tieData import *
import open3d as od
def scene(p,f):
 t=od.t.geometry.RaycastingScene(nthreads=1)
 t.add_triangles(od.core.Tensor.from_numpy(np.ascontiguousarray(p,'f')),od.core.Tensor.from_numpy(np.ascontiguousarray(f,'uint32')))
 return t
def surf(t,xy):
 y=np.c_[xy,np.full(len(xy),250.),np.zeros((len(xy),2)),-np.ones(len(xy))]
 return 250.-t.cast_rays(od.core.Tensor.from_numpy(np.ascontiguousarray(y,'f')),nthreads=1)['t_hit'].numpy()
k=D['Metalf']
def shell(key='Metal',omit=None):
 f=D[key+'f']
 if omit:f=f[np.logical_not(np.isin(f[:,0],np.hstack([components(key)[i]for i in omit])))]
 return scene(fl(D[key+'p']),f)
if __name__=='__main__':
 x=np.array([0,3,4,5,6,7,8,9,10,12,15,20,25,30,35]);y=np.arange(10,-46,-2);xy=np.column_stack([v.flatten()for v in np.meshgrid(x,y)])
 for k in [shell('Metal',[0,1,2]),shell(),shell('Pin')]:
  z=surf(k,xy).reshape(len(y),-1)
  print(x)
  for i,q in enumerate(z):
   if np.any(q>-100):print(y[i],np.maximum(q,-30).round(1))

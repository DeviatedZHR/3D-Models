from ring541math import *
from ring541opt import scene,od
def nearest(s,pts):
 outs=s.compute_closest_points(od.core.Tensor.from_numpy(np.ascontiguousarray(pts,'f')),nthreads=1)
 return np.min(length(outs['points'].numpy()-pts))
def pair(F):return np.unique(np.sort(np.vstack([F[:,[i,(i+1)%3]]for i in range(3)]),axis=1),axis=0)
re=pair(rf)
he=pair(F)
def dot(a,b):return np.einsum('ij,ij->i',a,b)
def go(r,w,rv,delta=0.36):
 keep=(np.maximum(w[he[:,0]],w[he[:,1]])>=r.min(0)-delta).all(1)&(np.minimum(w[he[:,0]],w[he[:,1]])<=r.max(0)+delta).all(1)
 E=he[keep]
 v1=nearest(scene(w),r)
 v2=nearest(rv,w[np.unique(E)])
 a,b=r[re].transpose(1,0,2);c,d=w[E].transpose(1,0,2)
 radius=min(v1,v2,delta)
 filt=(np.maximum(a[:,0],b[:,0])+radius)[:,None]>=np.minimum(c[:,0],d[:,0])[None,:]
 filt&=(np.minimum(a[:,0],b[:,0])-radius)[:,None]<=np.maximum(c[:,0],d[:,0])[None,:]
 u,v=np.where(filt)
 for k in [1,2]:
  mask=(np.minimum(a[u,k],b[u,k])-radius<=np.maximum(c[v,k],d[v,k]))&(np.maximum(a[u,k],b[u,k])+radius>=np.minimum(c[v,k],d[v,k]))
  u,v=u[mask],v[mask]
 s1=b[u]-a[u];s2=d[v]-c[v];s3=a[u]-c[v]
 A=dot(s1,s1);B=dot(s1,s2);C=dot(s2,s2);D=dot(s1,s3);E=dot(s2,s3);K=A*C-B*B
 t=(B*E-C*D)/np.maximum(K,1e-20)
 z=(A*E-B*D)/np.maximum(K,1e-20)
 m=(t>0)&(z>0)&(t<1)&(z<1)&(K>1e-20)
 v3=length(s3[m]+t[m,None]*s1[m]-z[m,None]*s2[m]).min(initial=np.inf)
 return [v1,v2,v3,min(v1,v2,v3)]
tag=sys.argv[-1]
raw=np.load(T/f'ring541{tag}.npz');Q=(raw['p']-Z0[:,None,:])@rot+R0
out=[]
for i in range(172):
 rv=od.t.geometry.RaycastingScene(nthreads=2);rv.add_triangles(od.core.Tensor.from_numpy(Q[i].astype('f')),od.core.Tensor.from_numpy(rf.astype('uint32')))
 out.append(go(Q[i],V[i],rv))
x=np.array(out)
print(x[171],x.min(0),x.max(0),x.argmin(0))
np.savez(T/f'ring541clearance{tag}.npz',data=x,sha=raw['sha'])

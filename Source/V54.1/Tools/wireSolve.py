from wireCurve import *
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix
from scipy.optimize import minimize
import sys
U=np.where(m)[0]
p=v[U];e=cKDTree(p).query_pairs(.006,output_type='ndarray')
cnt,j=connected_components(coo_matrix((np.ones(len(e)),e.T),shape=(len(p),len(p))),directed=False)
p0=np.array([p[j==i].mean(0)for i in range(cnt)])
tri=np.searchsorted(U,ff);tri=j[tri]
pairs=cKDTree(p0).query_pairs(13.,output_type='ndarray')
edge=np.unique(np.sort(np.c_[tri.ravel(),np.roll(tri,1,1).ravel()],axis=1),axis=0)
pairs=np.vstack([pairs,edge]);a,b=pairs.T
base=norm(p0[a]-p0[b])
weight=np.minimum(1.,(8./np.maximum(base,.01))**2);weight[-len(edge):]*=35
axis=np.clip((8-p0[:,1])/73,0,1);axis=axis*axis*(3-2*axis)
back=np.clip((p0[:,1]+4)/36,0,1);back=back*back*(3-2*back)
for d in [12.4,12.8,13.,13.4]:
 goal=axis[:,None]*np.array([-4.,-d,1.45])+back[:,None]*np.array([.42,-1.22,0])
 def fun(x):
  x=x.reshape(-1,3)
  pts=p0+x
  V=pts[a]-pts[b];le=norm(V)
  err=le-base;data=x-goal
  factor=.085
  loss=(weight*(err**2)).sum()+factor*(data**2).sum()
  g=factor*data;grad=V*(err*weight/np.maximum(le,1e-10))[:,None];np.add.at(g,a,grad);np.add.at(g,b,-grad)
  return loss,2*g.ravel()
 z=minimize(fun,goal.ravel(),jac=True,method='L-BFGS-B',options=dict(maxiter=320,ftol=2e-11))
 new=v.copy();new[U]+=z.x.reshape(-1,3)[j]
 E=lambda y:norm(y[ff]-np.roll(y[ff],1,1))
 print(d,'strain',np.percentile(E(new)/E(v),[0,1,5,50,95,99,100]),'shift',norm(new-v).max())
 np.save(T/f'wireD{d}.npy',new)


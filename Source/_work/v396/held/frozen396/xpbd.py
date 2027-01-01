"""Animated metric XPBD, length in mm, time in seconds, scalar per-node relative masses.
Input skin motion transports the material rest metric. Second-neighbour chords oppose bending.
The kinematic obstacle is a measured, smoothed separating halfspace. Offline result only.
"""
import numpy as np
from numba import njit
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
def roughmesh(rest,F,step):
 # Merge only on a solver copy. Identify a material point in each cell, then smoothly
 # embed the original skin with up to 6 graph-nearby compact interpolation weights.
 cells,inv=np.unique(np.rint(rest/step).astype('i'),axis=0,return_inverse=True);inv=inv.ravel()
 n=len(cells);m=len(rest)
 avg=coo_matrix((1/np.bincount(inv)[inv],(inv,np.arange(m))),shape=(n,m)).tocsr()
 x=avg@rest
 r=inv[F];mask=(r[:,0]!=r[:,1])&(r[:,0]!=r[:,2])&(r[:,1]!=r[:,2])
 tr=r[mask];edges=np.vstack([r[:,[0,1]],r[:,[1,2]],r[:,[2,0]]]);edges=np.unique(np.sort(edges,axis=1),axis=0)
 edges=edges[edges[:,0]!=edges[:,1]]
 a,b=edges.T;net=coo_matrix((np.ones(len(a)*2),(np.r_[a,b],np.r_[b,a])),shape=(n,n)).tocsr()
 two=(net@net).tocoo();ok=(two.row<two.col)&(np.ravel(net[two.row,two.col])==0)
 bend=np.stack([two.row[ok],two.col[ok]],1);bl=np.linalg.norm(x[bend[:,0]]-x[bend[:,1]],axis=1)
 bend=bend[(bl>step*1.25)&(bl<step*3.2)]
 d,ind=cKDTree(x).query(rest,min(6,n));w=np.exp(-(d/(step*.92))**2)
 w/=w.sum(1,keepdims=True)
 lift=coo_matrix((w.ravel(),(np.repeat(np.arange(m),w.shape[1]),ind.ravel())),shape=(m,n)).tocsr()
 return avg,lift,x,tr,np.vstack([edges,bend]),len(edges)
@njit(cache=True)
def advance(X,contact,W,links,num_edges,mass,drag,grav,stretch,bend,fric,limit):
 T,n,_=X.shape;dt=1./48.;dt2=dt*dt;eps=1e-8;rel=np.zeros((n,3));prev=np.zeros((n,3))
 delta=np.zeros_like(X);x=np.zeros((n,3));L=len(links)
 l0=np.zeros(L);alpha=np.empty(L);winv=W/mass
 for i in range(L):alpha[i]=(stretch if i<num_edges else bend)/dt2
 for t in range(T):
  old=max(t-1,0);before=max(t-2,0)
  for i in range(L):
   a=links[i,0];b=links[i,1]
   u=X[t,a,0]-X[t,b,0];v=X[t,a,1]-X[t,b,1];z=X[t,a,2]-X[t,b,2]
   l0[i]=np.sqrt(u*u+v*v+z*z)
  for sub in range(2):
   lamb=np.zeros(L);press=np.zeros(n)
   for a in range(n):
    for c in range(3):
     base=rel[a,c];vel=(base-prev[a,c])*drag
     # inertial acceleration in transported coordinates, robust to source cuts
     acc=X[t,a,c]-2.*X[old,a,c]+X[before,a,c]
     vel-=.021*min(25.,max(-25.,acc))*W[a]
     if c==2:vel-=grav*9810.*dt2*W[a]
     prev[a,c]=base
     x[a,c]=X[t,a,c]+(base+vel)*(.45+.32*W[a])
   for it in range(6):
    for h in range(L):
     i=h if it%2==0 else L-1-h
     a=links[i,0];b=links[i,1]
     wa=winv[a];wb=winv[b]
     u=x[a,0]-x[b,0];v=x[a,1]-x[b,1];z=x[a,2]-x[b,2];l=np.sqrt(u*u+v*v+z*z)+eps
     dl=(l0[i]-l-alpha[i]*lamb[i])/(wa+wb+alpha[i]);lamb[i]+=dl
     ka=wa*dl/l; kb=wb*dl/l
     x[a,0]+=u*ka;x[a,1]+=v*ka;x[a,2]+=z*ka
     x[b,0]-=u*kb;x[b,1]-=v*kb;x[b,2]-=z*kb
    for a in range(n):
     w=winv[a]
     if w<1.e-6:continue
     u=contact[t,a,0];v=contact[t,a,1];z=contact[t,a,2];l=np.sqrt(u*u+v*v+z*z)
     if l<.05:continue
     u/=l;v/=l;z/=l
     dx=x[a,0]-X[t,a,0];dy=x[a,1]-X[t,a,1];dz=x[a,2]-X[t,a,2]
     signed=dx*u+dy*v+dz*z-l
     ac=.09+(.05*(1-W[a]))
     dlam=max(-press[a],(-signed-ac*press[a])/(w+ac));press[a]+=dlam
     dx-=prev[a,0];dy-=prev[a,1];dz-=prev[a,2];pn=u*dx+v*dy+z*dz
     dx-=u*pn;dy-=v*pn;dz-=z*pn
     mu=min(.22,fric*max(0.,w*dlam)/(np.sqrt(dx*dx+dy*dy+dz*dz)+eps))
     x[a,0]+=u*w*dlam-dx*mu;x[a,1]+=v*w*dlam-dy*mu;x[a,2]+=z*w*dlam-dz*mu
   for a in range(n):
    for c in range(3):
     val=x[a,c]-X[t,a,c]
     rel[a,c]=max(-limit,min(limit,val))*min(1.,W[a]*4)
  delta[t]=rel
 return delta


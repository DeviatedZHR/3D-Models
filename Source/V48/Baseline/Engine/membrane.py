"""Welded material edges with compliant bending links. Distances use bind geometry, no pose indices."""
from pose import *
from numba import njit
@lru_cache(None)
def topology(k):
 p=xyz[sel(k)]
 _,idx,c=np.unique(np.round(p,6),axis=0,return_index=True,return_inverse=True)
 t=c[tris(k)]
 edges={};spans=[]
 for u,v,w in t:
  for a,b,d in [(u,v,w),(v,w,u),(w,u,v)]:
   key=(min(a,b),max(a,b))
   if key in edges:spans.append([d,edges[key]])
   else:edges[key]=d
 def extract(e):
  a,b=e.T
  d=length(p[idx[a]]-p[idx[b]])
  e=e[(d>.00003)&(np.minimum(p[idx[a],2],p[idx[b],2])<1.136)]
  d=length(p[idx[e[:,0]]]-p[idx[e[:,1]]])
  I=np.argsort(-d)
  return np.ascontiguousarray(e[I]),np.ascontiguousarray(d[I])
 return idx,c,*extract(np.array(list(edges))),*extract(np.array(spans))
@njit(cache=True)
def integrate(Q,B,G,T,d,H,h,N,ratio):
 for f in range(len(Q)):
  if np.max(G[f])<.0001:continue
  P=Q[f]
  for it in range(N):
   if it<N-6:
    for i in range(len(P)):
     for k in range(3):P[i,k]+=.033*(B[f,i,k]-P[i,k])
   for mode in range(2):
    if mode==0 and it>=N-5:continue
    E=H if mode==0 else T
    for l in range(len(E)):
     a=E[l,0];b=E[l,1];ma=G[f,a];mb=G[f,b]
     if ma+mb<.0001:continue
     L=h[l] if mode==0 else d[l]
     x=P[a,0]-P[b,0];y=P[a,1]-P[b,1];z=P[a,2]-P[b,2]
     r=np.sqrt(x*x+y*y+z*z+1.e-18)
     # Bending across shared edges and narrow decorative hems uses independent compliance.
     minimum=(.57 if mode==0 else .44)*L
     maximum=(1.37 if mode==0 else ratio)*L
     if r>=minimum and r<=maximum:continue
     lam=(1-min(maximum,max(minimum,r))/r)*(.21 if mode==0 else .88)/max(.94,ma+mb)
     P[a,0]-=lam*ma*x;P[a,1]-=lam*ma*y;P[a,2]-=lam*ma*z
     P[b,0]+=lam*mb*x;P[b,1]+=lam*mb*y;P[b,2]+=lam*mb*z
 return Q
def govern(X,k,t,W,N=24,ratio=1.275):
 idx,c,T,d,H,h=topology(k);B=np.ascontiguousarray(X[:,idx])
 a=integrate(B.copy(),B,np.ascontiguousarray(t[:,idx]),T,d,H,h,N,ratio)
 return X+W[...,None]*(a[:,c]-X)


@lru_cache(None)
def mls(k,width):
 # Linear precision in the sheet tangent space, with regularisation across folded seams.
 p=xyz[sel(k)]
 d,idx=cKDTree(p).query(p,k=100)
 q=p[idx]-p[:,None,:]
 area=length(np.cross(*np.diff(p[tris(k)],axis=1).transpose(1,0,2)))
 A=np.bincount(tris(k).ravel(),weights=np.repeat(area,3),minlength=len(p))
 W=np.exp(-.5*(d/width)**2)*np.maximum(A[idx],.000005)
 W/=W.sum(1,keepdims=True)
 x=np.concatenate([np.ones((*W.shape,1)),q/width],axis=2)
 G=x.transpose(0,2,1)*W[:,None]
 H=np.linalg.inv(G@x+np.diag([0, .0015, .0015, .0015]))
 m=(H@G)[:,0,:]
 return csr_matrix((m.ravel(),(np.arange(len(p)).repeat(m.shape[1]),idx.ravel())),shape=(len(p),len(p)))
def smooth_surface(k,X,width):
 return apply(mls(k,width),X)

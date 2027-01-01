"""Restrict excessive stretch inside a sewn sleeve. Contact goals are weak springs.
Position-welded cloth graph with split normals and exact Dirichlet pins."""
import numpy as np
from numba import njit
from .skin import xyz,sel,tris
from .guard50 import ranges,ramp
from functools import lru_cache
@lru_cache(None)
def pattern(k):
 p=xyz[sel(k)]
 q,src,m=np.unique(p,axis=0,return_index=True,return_inverse=True)
 ds=ranges[str(k)+'_mm'][src]
 t=m[tris(k)]
 e=np.unique(np.sort(np.r_[t[:,:2],t[:,1:],t[:,[0,2]]],axis=1),axis=0)
 e=e[ds[e].min(1)<140.]
 length=np.linalg.norm(q[e[:,1]]-q[e[:,0]],axis=1)
 mobility=(ds>0)*ramp(ds,148.,119.)
 order=np.argsort(-length,kind='stable')
 return src,m,e[order],length[order],mobility
@njit(cache=True)
def relax(x,e,L,W,loops,scale):
 target=x.copy()
 for f in range(len(x)):
  p=x[f]
  for it in range(loops):
   # Use forward/back sweeps to remove directional bias. Low tether for final sweeps.
   tether=.023*(1.-it/loops)**2
   for i in range(len(W)):
    if W[i]>0:
     for h in range(3):p[i,h]+=(target[f,i,h]-p[i,h])*tether
   for jj in range(len(e)):
    j=jj if it%2==0 or it>=loops-8 else len(e)-1-jj
    if it>=loops-8 and L[j]>.013*(loops-it)/8:continue
    a,b=e[j,0],e[j,1]
    wa=W[a];wb=W[b]
    if wa+wb<1e-6:continue
    x0=p[b,0]-p[a,0];x1=p[b,1]-p[a,1];x2=p[b,2]-p[a,2]
    ll=np.sqrt(x0*x0+x1*x1+x2*x2)
    upper=L[j]*scale+.00016
    lower=L[j]*.58
    if ll>upper:amt=(ll-upper)/ll
    elif 1.e-7<ll<lower:amt=.48*(ll-lower)/ll
    else:continue
    amt=amt*min(.94,.0045/L[j])/(wa+wb)
    for h in range(3):
     v=(p[b,h]-p[a,h])*amt
     p[b,h]+= -wb*v;p[a,h]+=wa*v
 return x
def project(k,pos,loops=22,scale=1.58):
 src,m,e,L,W=pattern(k)
 Q=relax(pos[:,src].copy(),e,L,W,loops,scale)
 return Q[:,m]


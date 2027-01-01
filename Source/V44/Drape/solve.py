"""V44 drape. Corrective offsets evaluated *after* Fit + skin; no change to animation or body.
Run from Drape after collect.py (Blender). SI, Z up; armature-local here means moving pelvis azimuth.
"""
from base import *
import scipy.sparse as sp
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
import numba as nb
import time
nb.set_num_threads(min(nb.get_num_threads(),5))
def smooth(x,a,b):
 u=((x-a)/(b-a)).clip(0.,1.);return u*u*(3.-2.*u)
def blur(x,s):
 return np.concatenate([gaussian_filter1d(y,s,axis=0,mode='nearest',truncate=3.0) for y in [x[:576],x[576:]]])
def coords(n):return ((A[n]-B[:,None,:])@R).astype('f')
def outloc(x):return (x@R.transpose(0,2,1)).astype('f')
def inv(x):return x@R
def orient(x):return x/length(x)[...,None].clip(1e-7)
def weigh(p,q,s,mode=0):
 # Weighted local affine fit, with a null-axis regularizer to keep layer separation.
 t=cKDTree(p)
 d,i=t.query(q,min(116,len(p)))
 w=np.exp(-.5*(d/s)**2);w/=w.sum(1,keepdims=True).clip(1e-30)
 if mode:
  pp=p[i]-q[:,None,:]
  c=np.sum(w[:,:,None]*pp,1)
  diff=pp-c[:,None,:]
  E=np.einsum('nki,nkj->nij',diff*w[:,:,None],diff)+np.eye(3)*(mode**2)
  w=w*(1-np.einsum('ni,nij,nkj->nk',c,np.linalg.inv(E),diff))
 return sp.coo_matrix((w.astype('f').ravel(),(np.repeat(np.arange(len(q)),w.shape[1]),i.ravel())),shape=(len(q),len(p))).tocsr()
def proj(W,x):
 return (W@x.transpose(1,0,2).reshape(x.shape[1],-1)).reshape(W.shape[0],len(x),3).transpose(1,0,2)
def cloth(P0,X):
 # Strong hip flexion identified from actual thighs. Front lap only.
 a=coords(849)
 z=-(a[:,abs(P[849][:,2]-.555)<.024,1]).mean(1)
 t=blur(smooth(z,.14,.307),.84)
 x,y,h=P0.T
 b=smooth(h,1.061,.952)*smooth(y,.015,-.112)
 W=weigh(P0,P0,.054,.015)
 # don't smooth the original dress; regularize the world-space skin displacements on the curved rest shell
 d=(X-P0.astype('f')).copy()
 u=(proj(W,d)-d)
 v=proj(W,u)
 u=u*1.03+v*.37
 return X+(b[None,:]*t[:,None])[...,None].astype('f')*u
def handproxies(side):
 h=848 if side==1 else 844
 g=941 if side==1 else 942
 m=938 if side==1 else 939
 p=coords(h)[:,np.flatnonzero(H[h])[::9]]
 b=coords(g)
 c=coords(m)[:,::2]
 # dominant normal changes from lateral flank to front, then follows a supported palm onto the lap.
 center=blur(p.mean(1),1.25);x=center[:,0];y=center[:,1];z=center[:,2]
 pitch=smooth(-y,.173,.290)*smooth(z,.84,1.04)
 center[:,0]*=1.49-pitch*.87
 center[:,1]=np.minimum(-.011,y+.034)
 center[:,2]=pitch*.41
 n=orient(center)
 nc=blur(b.mean(1),1.0);nc[:,0]*=1.53;nc[:,1]=np.minimum(-.01,nc[:,1]+.051);nc[:,2]=smooth(-nc[:,1],.12,.245)*.042
 return [(p,n.astype('f'),.009,.101),(b,orient(nc).astype('f'),.012,.068),(c,np.tile([side,0,0],(len(frames),1)).astype('f'),.008,.034)]
@nb.njit(cache=True,parallel=True)
def push(g,p,n,r,cap):
 # Compute one-sided shadow of proxy spheres along a support normal, smoothly extended as a cone outside contact.
 # Includes a thickness term for triangle interpolation. No movement in zones outside the contact cone.
 out=np.zeros(g.shape[:2],np.float32)
 for f in nb.prange(len(g)):
  nx,ny,nz=n[f]
  lx,ly,lz=(p[f,0,0],p[f,0,1],p[f,0,2])
  hx,hy,hz=lx,ly,lz
  for j in range(p.shape[1]):
   x,y,z=p[f,j]
   lx=min(lx,x);ly=min(ly,y);lz=min(lz,z)
   hx=max(hx,x);hy=max(hy,y);hz=max(hz,z)
  pad=cap+.025
  for i in range(g.shape[1]):
   x,y,z=g[f,i]
   if x<lx-pad or x>hx+pad or y<ly-pad or y>hy+pad or z<lz-pad or z>hz+pad: continue
   v=0.
   for j in range(p.shape[1]):
    a=x-p[f,j,0];b=y-p[f,j,1];c=z-p[f,j,2]
    s=a*nx+b*ny+c*nz
    if s+r<=v or s>cap+.045:continue
    h2=a*a+b*b+c*c-s*s
    limit=s+r-v+.015
    if h2>2.56*limit*limit:continue
    d=np.sqrt(max(0.,h2))
    val=s+r-.75*max(0.,d-.007)
    if s>cap+.014:val*=max(0.,(cap+.045-s)/.031)
    v=max(v,val)
   out[f,i]=min(cap,v)
 return out
def shell(q,d,n):
 # Hardware follows the pressure field as rigid connected groups.
 from scipy.sparse.csgraph import connected_components
 e=I[n][:,:2];T=I[n]
 h=sp.coo_matrix((np.ones(T.size),(T.ravel(),np.roll(T,1,axis=1).ravel())),shape=(len(P[n]),)*2)
 count,idx=connected_components(h,directed=False)
 means=np.array([P[n][idx==k].mean(0) for k in range(count)])
 W=weigh(q,means,.023)
 return proj(W,d)[:,idx]

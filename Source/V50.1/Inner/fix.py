"""V50.1 underdress skin and mapped-panel corrections, metres, no clip IDs."""
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from functools import lru_cache
D=Path(__file__).resolve().parent
def gate(t):
 z=np.clip(t,0.,1.)
 return z*z*(3.-2*z)

@lru_cache(maxsize=1)
def data():
 with np.load(D/'support.npz') as obj:return dict(obj)

@lru_cache(maxsize=1)
def smooth_map():
 a=data()
 t=a['F'];p=a['P']
 e=np.vstack((t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]))
 e=np.unique(np.vstack((e,e[:,::-1])),axis=0)
 length=np.linalg.norm(p[e[:,0]]-p[e[:,1]],axis=-1)
 B=csr_matrix((1./np.maximum(.003,length),e.T),shape=(len(p),len(p)))
 W=B.multiply(1./np.asarray(B.sum(axis=1))).tocsr()
 return W

def fix975(raw,mapped):
 """Regularise body deltas locally on the actual cloth chart. Locked upper rim, yoke and hem."""
 a=data(); W=smooth_map()
 raw=np.asarray(raw);mapped=np.asarray(mapped);delta=mapped-raw
 if not np.any(delta):return mapped.copy()
 old=delta.copy()
 for _ in range(8):
  delta+=a['effective'][:,None]*.67*(W@delta-delta)
 # For a large displacement relative to its neighbourhood, apply only a
 # fraction of the smoothing, leaving normal support to the body.
 u=raw+.35*delta+.65*old
 t=a['F']
 x,y,z=raw[t].transpose(1,0,2)
 ref=np.cross(y-x,z-x)
 norm=np.linalg.norm(ref,axis=1)
 n=ref/np.maximum(1.e-14,norm[:,None])
 # Project the signed area along the local skinned normal. Preserve the
 # physical connections, including shoulder arcs and the high-rise opening.
 mass=a['effective']
 for _ in range(36):
  x,y,z=u[t].transpose(1,0,2)
  c=.38*norm-np.sum(np.cross(y-x,z-x)*n,axis=1)
  active=c>1.e-10
  if not active.any():break
  e=t[active]
  g=np.cross(np.stack((y-z,z-x,x-y),axis=1)[active],n[active,None,:])
  den=np.sum(g*g*mass[e,None],axis=(1,2))
  dx=g*mass[e,None]*(c[active]/np.maximum(den,1.e-9))[:,None,None]
  upd=np.zeros_like(u)
  np.add.at(upd,e,dx)
  u+=.83*upd/np.maximum(1,np.bincount(e.ravel(),minlength=len(u)))[:,None]
 # Apply only over a compressed area and its feathered neighbourhood.
 x,y,z=mapped[t].transpose(1,0,2)
 score=gate((.54-np.sum(np.cross(y-x,z-x)*n,axis=1)/np.maximum(1.e-16,norm))/.31)
 risk=np.zeros(len(raw))
 np.maximum.at(risk,t.ravel(),np.repeat(score,3))
 for _ in range(6):risk=np.maximum(risk,W@risk)
 # Do not spend pre-existing normal clearance on a tangential adjustment.
 normal=np.zeros_like(raw)
 for h in range(3):np.add.at(normal,t[:,h],ref)
 normal/=np.maximum(1.e-16,np.linalg.norm(normal,axis=1,keepdims=True))
 step=u-mapped
 step-=np.minimum(0.,np.sum(normal*step,axis=1))[:,None]*normal
 step[mass==0]=0
 return mapped+risk[:,None]*step

@lru_cache(maxsize=1)
def support_kernel():
 # Same rest field on duplicate UV points, never kNN on a folded posed mesh.
 x=data()['dress']
 d,i=cKDTree(x).query(x,k=64)
 a=np.exp(-.5*(d/.022)**2)
 a/=a.sum(axis=1,keepdims=True)
 return csr_matrix((a.ravel(),(np.arange(len(x)).repeat(64),i.ravel())),shape=(len(x),len(x)))

def skirt(p,rot,pos,body=None):
 """Thigh-driven support on front apron. Input already includes pose.form and seat.form_seat.
    Optional body is actual 0972 posed surface with deltas. Returns world-space offset."""
 a=data(); idx=a['skirt']; B=pos[1];R=rot[1]
 if body is None:
  ids=a['J'];q=a['T'];w=a['W'];bind=a['bind']
  Y=(w[...,None]*(np.einsum('nkij,nkj->nki',rot[ids],q[:,None]-bind[ids])+pos[ids])).sum(1)
 else:Y=body[a['thigh']]
 Y=(Y-B)@R
 x=(p[idx]-B)@R
 out=np.zeros_like(p)
 for sign,h in [(1,101),(-1,109)]:
  direction=(pos[h+2]-pos[h])@R
  strength=gate((np.arctan2(-direction[1],-direction[2])-.55)/.78)
  if strength<=1.e-5:continue
  q=Y[a['side']==sign]
  dd,ii=cKDTree(q[:,:2]).query(x[:,:2],k=min(24,len(q)))
  offsets=q[ii,2]-x[:,None,2]
  # Soft support envelope over visible top surface of the thigh in pelvis space.
  e=offsets+.006-.5*dd**2/.025
  near=np.max(e,axis=1)
  delta=np.maximum(0.,near)
  blend=gate((.064-dd.min(1))/.045)*gate((.115-delta)/.045)*gate((sign*x[:,0]+.035)/.067)
  dz=delta*strength*blend*a['apron']
  out[idx]+=dz[:,None]*R[None,:,2]
 # The local envelope estimate loses confidence when the thigh is very
 # far above the patch (e.g. the seat-facing layer). Blend on material space.
 d=np.linalg.norm(out,axis=-1)
 return support_kernel()@(out/(1.+(d/.055)**2)[:,None])


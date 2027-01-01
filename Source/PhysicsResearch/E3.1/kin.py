# E3-C math and local surface query (from E3/arm.py ec666233, E3/lab.py efc806e2).
# Do not import the earlier experiment's environment or write to its JIT directory.
from base import *
import geometry as geo
from scipy.spatial.transform import Rotation as Rot
from scipy.ndimage import gaussian_filter1d
from functools import lru_cache
def unit(v):return v/np.maximum(norm(v,axis=-1,keepdims=True),1e-12)
def dot(a,b):return (a*b).sum(-1)
def toq(m):return Rot.from_matrix(m.reshape(-1,3,3)).as_quat().reshape(m.shape[:-2]+(4,))
def exp(u):return Rot.from_rotvec(u.reshape(-1,3)).as_matrix().reshape(u.shape[:-1]+(3,3))
def logR(u):return Rot.from_matrix(u.reshape(-1,3,3)).as_rotvec().reshape(u.shape[:-2]+(3,))
def mv(m,x):return np.einsum('...ij,...j->...i',m,x)
import ast
from numba import njit
from math import sqrt
from geometry import refit,build_forest,ray_hits,diff,cross,along
def load_kernel():
 p=P.parent/'surface.py';code=ast.parse(p.read_bytes())
 code.body=[x for x in code.body if isinstance(x,ast.FunctionDef) and x.name in ('foot','near_tri','box','query')]
 scope=dict(globals(),dot=geo.dot)
 exec(compile(code,str(p),'exec'),scope)
 return scope['query']
query=load_kernel()
def body_raw(anim):
 R,B=gl.matrices(anim)
 return drive.lbs(drive.body,R,B*1000)
def body(anim):
 x=body_raw(anim);d=drive.body_delta(anim)
 x[:,d['body_idx']]+=d['body']*1000
 return x
@lru_cache(None)
def volume():
 r=drive.reg;p=drive.p;f=drive.face
 ok=((r==2)&(p[:,2]<1110.1))|(r==3)|(r>=10)
 t=f[ok[f].all(1)]
 e=np.c_[t.ravel(),np.roll(t,-1,axis=1).ravel()]
 _,inv,cnt=np.unique(np.sort(e,axis=1),axis=0,return_inverse=True,return_counts=True)
 b=e[cnt[inv.ravel()]==1];ring=np.unique(b)
 assert len(ring)==len(b)==64 and abs(p[ring,2]-1110).max()<.01
 t=np.vstack([t,np.c_[b[:,1],b[:,0],np.full(len(b),len(p))]]).astype('i')
 ix,n,_=build_forest(np.vstack([p,p[ring].mean(0)]),t,np.zeros(len(t),'i'))
 return t[ix],n,ring
def obstacle(x):
 t,n,r=volume();v=np.vstack([x,x[r].mean(0)])
 return v,t,n,refit(v,t,n)
@lru_cache(None)
def fingers(side):
 j=41+27*side;p=drive.p
 return np.flatnonzero((drive.reg==8+side)&((p-gl.bind[j]*1000)@unit(gl.bind[j+4]-gl.bind[j])>15))
def query_seq(obs,points,cut=140.):
 return np.stack([query(np.ascontiguousarray(u),*s,cut,True)[:,:4] for s,u in zip(obs,points)])
def branch(j):
 parents=np.array([b['parent'] if b['parent'] is not None else -1 for b in gl.rig])
 found={j}
 for i in range(j+1,len(parents)):
  if parents[i] in found:found.add(i)
 return sorted(found)
def cliplen(x,d):return x*np.minimum(1,d/np.maximum(norm(x,axis=-1,keepdims=True),1e-12))
def eye(n):return np.eye(n)
def skew(a):
 b=np.zeros(a.shape+(3,));b[...,0,1]=-a[...,2];b[...,0,2]=a[...,1];b[...,1,2]=-a[...,0]
 return b-b.swapaxes(-1,-2)
def left(v):
 d=norm(v,axis=1)[:,None,None];m=skew(v);s=np.maximum(d,1.e-4)
 return eye(3)+((1-np.cos(s))/s**2)*m+((s-np.sin(s))/s**3)*(m@m)
def degrees(v):return np.rad2deg(norm(v,axis=-1))
def joint_data(a,s):
 j=37+27*s
 S,E,W=a[:,[j,j+2,j+4],4:].astype(float).transpose(1,0,2)*1000
 hinge=unit(np.cross(E-S,W-E))
 angle=np.arccos(np.clip(dot(unit(E-S),unit(W-E)),-1,1))
 return S,E,W,hinge,angle
def rotation(q,S,E,W,h):
 A=exp(q[:,:3]);B=A@exp(q[:,3:4]*h);C=B@exp(q[:,4:])
 y=S+mv(A,E-S)
 return A,B,C,y,y+mv(B,W-E)
def retarget(a,q,s):
 b=a.copy();j=37+27*s;S,E,W,h,theta=joint_data(a,s)
 A,B,C,y,w=rotation(q,S,E,W,h)
 R,X=gl.matrices(a)
 for k,U,f,g in [(j,A,S,S),(j+2,B,E,y),(j+4,C,W,w)]:
  inds=branch(k)
  quat=toq(U[:,None]@R[:,inds])
  quat*=np.where(dot(quat,a[:,inds,:4])<0,-1,1)[...,None]
  b[:,inds,:4]=quat
  b[:,inds,4:]=((X[:,inds]*1000-f[:,None])@U.swapaxes(1,2)+g[:,None])*.001
 b[np.max(abs(q),axis=1)<1e-10]=a[np.max(abs(q),axis=1)<1e-10]
 return b

class Arm:
 def __init__(self,a,s,x,obs,phase):
  self.a=a;self.s=s;self.obs=obs;self.n=len(x);self.phase=phase
  self.S,self.E,self.W,self.h,self.theta=joint_data(a,s);self.ids=ids=fingers(s)
  self.X=x[:,ids]-self.W[:,None]
  self.palm=(a[:,42+27*s,4:].astype(float)*1000-self.W)*.5
  self.sub=np.unique(np.round(drive.p[ids]/8.),axis=0,return_index=True)[1]
  self.d0=query_seq(obs,self.X[:,self.sub]+self.W[:,None])[:,:,0].min(1)
  R,B=gl.matrices(a);B*=1000
  hip=101+8*s;self.axis=unit(B[:,hip+2]-B[:,hip])
  self.out=(1-2*s)*R[:,1,:,0];self.front=-R[:,1,:,1]
  self.out[:,2]*=.25;self.front[:,2]=0
  self.support=phase=='support' and min(self.d0)<0
  self.sliding=phase=='slide'
  self.sample=np.arange(self.n)
  self.pen=gaussian_filter1d(np.maximum(0.,-self.d0+1),1.4)
  self.D1=np.diff(eye(self.n),axis=0);self.D2=np.diff(self.D1,axis=0)
  # Relative palm drift target through the original material attachment.
  # Only the tangential components are regularized in the support hypothesis.
  self.vel=np.zeros((self.n-1,3));self.tan=np.zeros((self.n-1,3,3))
  for i in range(self.n-1):
   p=self.W[i]+self.palm[i];v,t,n,b=obs[i]
   z=query(p[None],*obs[i],180.,True)[0]
   tri=t[int(z[-1])];normal=z[1:4];self.tan[i]=eye(3)-np.outer(normal,normal)
   bary=np.linalg.lstsq(np.vstack([v[tri].T,np.ones(3)]),np.r_[p-z[0]*normal,1.],rcond=None)[0]
   bary=np.clip(bary,0,1);bary/=max(bary.sum(),1e-8)
   self.vel[i]=bary@(obs[i+1][0][tri]-v[tri])
 def limit(self,q):
  q=q.copy();q[:,:3]=cliplen(q[:,:3],.53)
  q[:,3]=np.clip(q[:,3],np.maximum(-.53,.05-self.theta),np.minimum(.53,2.70-self.theta))
  q[:,4:]=cliplen(q[:,4:],.53)
  return q
 def fk(self,q):
  A,B,C,E,W=rotation(q,self.S,self.E,self.W,self.h)
  dS=left(q[:,:3]);dh=mv(A,self.h);dH=B@left(q[:,4:])
  def jac(x):
   return np.concatenate([-skew(x-self.S)@dS,np.cross(dh,x-E)[:,:,None],-skew(x-W)@dH],2)
  return E,W,C,jac(W),jac, (dS,dh,dH)
 def contact(self,q,sub=True):
  _,W,C,*_=self.fk(q)
  X=(self.X[:,self.sub] if sub else self.X)@C.swapaxes(1,2)+W[:,None]
  return X,query_seq(self.obs,X)
 def seed(self,direction):
  q=np.zeros((self.n,7))
  if direction is None:return q
  target=self.W+direction*np.minimum(129,self.pen[:,None]*1.45+11)
  for _ in range(6):
   E,W,C,J,jac,g=self.fk(q)
   L=np.zeros((self.n,3,7));L[:,:,:3]=g[0];L[:,:,3]=g[1];L[:,:,4:]=g[2]
   M=np.concatenate((J,105*L,eye(7)[None]*np.array([56,56,56,44,60,60,60])+np.zeros((self.n,1,1))),1)
   d=np.c_[target-W,-105*logR(C),-q*np.array([56,56,56,44,60,60,60])]
   step=np.linalg.solve(M.swapaxes(1,2)@M,(M.swapaxes(1,2)@d[:,:,None]))[:,:,0]
   q=self.limit(q+cliplen(step,.26))
  return q

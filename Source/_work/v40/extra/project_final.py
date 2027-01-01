from pathlib import Path
import numpy as np,sys,runpy
from mathutils.bvhtree import BVHTree
from mathutils import Quaternion
p=Path(__file__).resolve().parent;w=p.parents[1]
a=np.load(p/'lapbase.npz');N=a['N'];X=a['X'];M=a['M']
query=np.load(p/'H_state.npz');mask=np.load(w/'v396/palm/zone_ref.npy')
T,Y,B=query['T'],query['X'],query['M']
ops=runpy.run_path(str(w/'v396/palm/solve.py'))
cast=ops['cast'];ss=ops['ss'];up=np.array([0.,0.,1.]);Q=np.load(p/'H.npz')['q']
faces=[a['F'+str(i)] for i in range(7)];S=np.vstack([faces[i]+N[i]-N[2] for i in range(2,7)]).tolist()
def turn(v,w,rot):
 a=np.linalg.norm(rot)
 return (v-w)@np.asarray(Quaternion((rot/max(1.e-12,a)).tolist(),a).to_matrix()).T+w if a>1.e-7 else v.copy()
I=np.zeros_like(Q)
for j,t in enumerate(T):
 k=t-911;tr=BVHTree.FromPolygons(X[k,N[2]:].tolist(),S,all_triangles=True)
 for h in [0,1]:
  rot=B[k,h,:3,:3];W=B[k,h,:3,3]*1000;H=Y[j,h]
  y=(H-W)@rot[:,1]
  zi=np.flatnonzero(y>-8)
  K=H[zi];z=mask[h,zi]
  d=-cast(K,tr,up,130.);minimum=d.min()
  if minimum<-40 or minimum>17:continue
  if minimum<-10:
   I[k,h,2]=ss(minimum,-40,-11)*12;continue
  if minimum>.5 and min(d[z==0].min(),d[z==1].min())<4.7 and d[(z>=3)&(z<=6)].min()<4.7:continue
  idx=np.unique(np.r_[np.arange(0,len(d),8),np.where(d<minimum+3)[0][::2],d.argmin()])
  V=K[idx];g=d[idx];f=z[idx]
  coeff=[]
  for x in [np.array([1.,0.,0.]),np.array([0.,1.,0.]),np.array([0.,0.,1.])]:
   coeff.append(np.clip((-cast(turn(V,W,x*.014),tr,up,130.)-g)/.014,-200.,200.))
  th=np.array(np.meshgrid(np.linspace(-.069,.069,9),np.linspace(-.119,.119,11),[-.048,0,.048])).reshape(3,-1).T
  pred=g+th@np.stack(coeff)
  dz=np.clip(.95-pred.min(1),-4.,12.)
  def loss(v,dz,q,f):
   val=88*np.sum(q*q,1)+.04*dz**2
   for rg in [f<=1,(f>=3)&(f<=6)]:val+=np.clip(v[:,rg].min(1)+dz-2.0,0,22)**2
   return val
  best=1e9
  for i in np.argsort(loss(pred,dz,th,f))[:4]:
   r=th[i];u=-cast(turn(V,W,r),tr,up,130.);z0=np.clip(.85-u.min(),-3.5,12)
   score=loss(u[None],np.array([z0]),r[None],f)[0]
   if score<best:I[k,h,2]=z0;I[k,h,3:6]=r;best=score
Z=np.pad(I,[(1,1),(0,0),(0,0)],mode='edge');mix=.19*Z[2:]+.62*Z[1:-1]+.19*Z[:-2]
for j,t in enumerate(T):
 k=t-911;tr=BVHTree.FromPolygons(X[k,N[2]:].tolist(),S,all_triangles=True)
 for h in (0,1):
  if max(abs(mix[k,h]))<1.e-6:continue
  rot=B[k,h,:3,:3];W=B[k,h,:3,3]*1000;H=Y[j,h]
  y=(H-W)@rot[:,1];K=H[y>-8];d0=-cast(K,tr,up,130.)
  u=-cast(turn(K,W,mix[k,h,3:6]),tr,up,130.)
  z0=max(.81-u.min(),mix[k,h,2]-.16)
  if d0.min()>=-13:mix[k,h,2]=z0
  print(t,h,round(d0.min(),1),mix[k,h,2:6].round(3),flush=True)
for k in range(len(Q)):
 for h in (0,1):
  def quat(v):
   a=np.linalg.norm(v);return Quaternion((v/a).tolist(),a) if a>1.e-8 else Quaternion()
  m=quat(mix[k,h,3:6])@quat(Q[k,h,3:6])
  Q[k,h,3:6]=np.array(m.to_exponential_map());Q[k,h,2]+=mix[k,h,2]
np.savez(p/'J.npz',q=Q)

"""Second pass over the three compliant flaps. Generate release.npz from support.py samples."""
from pathlib import Path
import numpy as np,sys
from mathutils import Euler
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
T=np.arange(1040,1076)
F=[a.tolist()for a in np.load(p/'support.npz').values()]
X=[[np.array(a,float)for a in np.load(p/f'sup{t}.npz').values()]for t in T]
def tree(i,Y):
 return BVHTree.FromPolygons(Y.tolist(),F[i],all_triangles=True)
Z=[[tree(i,q)for i,q in enumerate(x)]for x in X]
result={}
for i in (8,9,10):
 M=X[0][i]
 origin=np.array([(-4 if i==9 else 3),-123,1264])
 u=np.clip((1270-M[:,2])/44,0,1);u=(u*u*(3-2*u))[:,None]
 w=u*np.clip((1263-M[:,2])/160,0,1)[:,None]
 rng=np.random.default_rng(i)
 A=np.vstack([np.zeros((1,6)),(rng.random((505,6))-.5)*[.84,1.04,.67,22,21,18]])
 A[:,1]+=(.14 if i==10 else -.1 if i==9 else .07)
 A[0]=0
 A[180:,1]+=((-.24 if i==9 else .25))
 A[180:,3:]+=np.array([(-1 if i!=9 else 1)*12,0,0])
 R=np.array([np.array(Euler(t[:3]).to_matrix())-np.eye(3)for t in A])
 Q=R@(M-origin).T
 D=Q.transpose(0,2,1)*u + (.18*w+.82*u)*A[:,None,3:]
 mag=np.linalg.norm(D,axis=2).max(-1)
 ids=np.flatnonzero(mag<(83 if i==10 else 55));D=D[ids]
 if True:
  extra=np.load(p/'response.npz')[str(i)][13:24]
  D=np.concatenate([D[:42],extra,np.array([e*f for e in extra for f in [.45,.75,.95,1.05]]),
                    np.array([e+u*np.array([r,q,h])for e in extra for r in [-5,0,5]for q in [-5,3]for h in [-7,4]])])
 mag=np.linalg.norm(D,axis=2).max(-1)
 gram=D[:,::10,:].reshape(len(D),-1);gram=gram[:,::2]
 pair=np.maximum(0,np.sum(gram**2,axis=1)[:,None]+np.sum(gram**2,axis=1)[None,:]-2*gram@gram.T)/gram.shape[-1]*2.0
 hits=[0,1,2,3,4,5,6,7]+(list(range(8,i)) if i==10 else [17-i])
 def score(j,q):
  tr=tree(i,q);c=[len(tr.overlap(Z[j][h]))for h in hits]
  return np.array([sum(c[:4]),sum(c[4:8]),sum(c[8:])])
 BB=np.zeros((len(T),len(D),3))
 for j,t in enumerate(T):
  BB[j,0]=score(j,X[j][i])
  if BB[j,0].sum():
   for k,d in enumerate(D[1:],1):BB[j,k]=score(j,X[j][i]+d)
 penalty=BB@np.array([9.0,1,7.])
 loss=np.where(penalty>0,285.+32*np.sqrt(penalty)+2.7*penalty,0)+mag[None,:]**1.42*.78
 mask=penalty[:,0]==0
 loss[mask]+=mag[None,:]**1.2*.88
 loss[:3,1:]+=1e6;loss[-4:,1:]+=1e6
 prev=[];q=loss[0]
 for l in loss[1:]:
  a=q[:,None]+pair;prev.append(np.argmin(a,axis=0));q=l+np.min(a,axis=0)
 idx=[np.argmin(q)]
 for z in prev[::-1]:idx.append(z[idx[-1]])
 Y=D[idx[::-1]].copy()
 local=np.arange(-2,3);wt=np.exp(-local**2/2.4);wt/=sum(wt)
 Y0=np.stack([np.roll(Y,int(j),axis=0) for j in local])
 Y=np.where(mask[:,None,None],0.98,.35) * ((Y0*wt[:,None,None,None]).sum(0)-Y)+Y
 Y[0]=Y[-1]=0;result[str(i)]=Y.astype('f')
 for j,t in enumerate(T):
  q=X[j][i]+Y[j];sc=score(j,q)
  if BB[j,0].sum() or sc.sum():print(i,t,'orig',BB[j,0].astype(int).tolist(),'new',sc.tolist(),'offset',np.linalg.norm(Y[j],axis=-1).max().round(1),flush=True)
  X[j][i]=q;Z[j][i]=tree(i,q)
np.savez_compressed(p/'release.npz',**result)

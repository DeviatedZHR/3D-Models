import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from trial import *
def load(i,Q):
 J=F[i];U,I,V=np.unique(Q.round(4),axis=0,return_index=True,return_inverse=True);V=V.ravel()
 T=V[J];L,R=np.unique(np.sort(np.c_[T.ravel(),np.roll(T,1,axis=1).ravel()],axis=1),axis=0).T
 pair=np.r_[L,R];opp=np.r_[R,L];cnt=np.bincount(pair,minlength=len(U)).clip(1)[:,None];P=Q[I].copy()
 def diffuse(A):
  return np.stack([np.bincount(pair,weights=w[opp],minlength=len(U))for w in A.T],1)/cnt
 def hit(A):
  tr=tree(A,T)
  C=tr.overlap(tr);C=np.asarray(C).reshape(-1,2)
  if not len(C):return C
  C=C[C[:,0]<C[:,1]]
  ids=T[C]
  return C[~np.any(ids[:,0,:,None]==ids[:,1,None,:],axis=(1,2))]
 def sat(A,C):
  f=T[C];g=A[f];edges=g-np.roll(g,1,axis=2);nf=np.cross(edges[:,:,0],edges[:,:,1])
  axes=np.concatenate((nf,np.cross(edges[:,0,:,None],edges[:,1,None,:]).reshape(-1,9,3)),axis=1)
  axes/=np.linalg.norm(axes,axis=2,keepdims=1).clip(1e-13)
  axes=np.concatenate((axes,-axes),axis=1)
  sep=(g[:,0,:,None,:]*axes[:,None,:,:]).sum(3).min(1)-(g[:,1,:,None,:]*axes[:,None,:,:]).sum(3).max(1)
  sep[(axes**2).sum(2)<.95]=-1e4
  rank=sep.copy();rank[:,:2]+=.065;rank[:,11:13]+=.065
  k=rank.argmax(1);ix=np.arange(len(k));d=axes[ix,k];a=sep[ix,k]
  return d,(-a)
 def main(step=1):
  A=P.copy();best=A.copy();score=1e8
  for k in range(50):
   C=hit(A);pen=np.linalg.norm(A-P,axis=1)
   val=len(C)+.01*pen.max()+.0001*pen.sum()
   if val<score:score=val;best=A.copy()
   if not len(C):break
   d,a=sat(A,C)
   eps=(.10 if k<5 else .19)
   U0=d*(.5*(a+eps).clip(0,1.6))[:,None]
   f=T[C].reshape(-1,2,3)
   ind=f.ravel();D=np.repeat(np.stack((U0,-U0),axis=1),3,axis=1).reshape(-1,3)
   total=np.stack([np.bincount(ind,weights=w,minlength=len(U))for w in D.T],1)/np.bincount(ind,minlength=len(U)).clip(1)[:,None]
   # Continue displacements smoothly along the neighbouring fabric edges
   g=total
   for _ in range(4):g=np.where((np.linalg.norm(total,axis=1)>1e-8)[:,None],total,.77*diffuse(g))
   E=A-P+g*step
   E=.818*E+.182*diffuse(E)
   A=P+E
  print('result',i,len(hit(P)),len(hit(best)),round(np.linalg.norm(best-P,axis=1).max(),3),k,flush=True)
  return Q+(best-P)[V]
 return main
params=[13,9.8,5.2,1.5,0,3.2,0,4,7,4.95,3,0,1.3]
if __name__=='__main__':
 Y=shape(X,params)
 for i in [3,4,5,6,7,8,9,11,10]:
  Y[i]=load(i,Y[i])(1.6)
 print('extra',check(Y))
 np.savez(p/'trial.npz',**{str(i):q for i,q in enumerate(Y)})

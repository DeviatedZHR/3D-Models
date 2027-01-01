from pattern import *
from scipy.sparse.linalg import factorized
# Project proposed deformations to separating half-spaces in the calibration poses.
# Select the separating plane using the previously approved clothed fit.
def sat(h):
 P=np.array([d[str(i)+'p'][ids]for i,*ids in h])
 alpha=np.array([d[str(i)+'a']for i in h[:,0]])
 init=np.vstack([np.load(T/'pass4.npy'),np.zeros((len(orig)-N,3))]);ref=P+alpha[:,None,None]*init[h[:,1:]]
 a=ref[:,:3];b=ref[:,3:]
 e=np.roll(a,1,axis=1)-a;f=np.roll(b,1,axis=1)-b
 u=np.cross(e[:,0],e[:,1]);v=np.cross(f[:,0],f[:,1])
 cross=np.cross(e[:,:,None],f[:,None]).reshape(len(a),9,3)
 axes=np.concatenate([u[:,None],v[:,None],cross,np.cross(e,u[:,None]),np.cross(f,v[:,None])],1)
 axes/=np.maximum(1.e-15,L(axes))[:,:,None]
 axes=np.hstack([axes,-axes]);rd=np.swapaxes(axes,1,2)
 delta=(a@rd).min(1)-(b@rd).max(1)
 m=delta.argmax(1)
 norm=axes[np.arange(len(h)),m]
 gap=delta.max(1)
 alpha=np.array([d[str(i)+'a']for i in h[:,0]])
 A=np.repeat(h[:,1:4],3,axis=1).ravel()
 D=np.tile(h[:,4:],(1,3)).ravel()
 n=np.repeat(norm,9,0)
 a=P[:,:3];b=P[:,3:]
 bias=np.einsum('ij,ij->i',(a[:,:,None]-b[:,None]).reshape(-1,3),n)
 margin=np.maximum(.002,np.minimum(.12,.36*gap))
 return np.column_stack([A,np.minimum(N,D),n,(np.repeat(margin,9)-bias)/np.repeat(alpha,9)])
def stat(off):
 v=A@(p+off);r=(C@L(v))/ls
 for a in ['Dress_V','Dress_H','0940_V','0940_H']:
  h=np.array([n.startswith(a)for n in names]);print(a,np.round([ls[h]@r[h]/ls[h].sum(),r[h].min(),r[h].max()],4),flush=True)
def solve():
 start=np.load(T/'pass4.npy');I=sp.eye(N,format='csc')
 from scipy.spatial import cKDTree
 near=cKDTree(p).query_pairs(r=1.45,output_type='ndarray')
 X=incidence(*near.T,N)
 F=I*.18+E.T@sp.diags(25/(L(R)+.15)**1.45)@E+X.T@sp.diags(5/(L(X@p)+.17)**2)@X
 F=F.tocsc();M=factorized(F)
 active=np.empty((0,6));dp=start.copy()
 for iteration in range(7):
  q=p+dp;vec=E@q
  l=L(vec)
  target=1.765
  relevant=(np.vstack(ei)[:,1]<ix[2])&(L0>1)
  idx=relevant&(l>target*L0)
  ee=np.vstack(ei)[idx]
  ce=np.column_stack([ee,-vec[idx]/l[idx,None],-target*L0[idx]+np.sum(R[idx]*vec[idx],1)/l[idx]])
  low=np.where((q[:,2]<515.45)&(np.arange(N)<ix[2]))[0]
  extra=np.array([[i,N,0,0,1,515.55-p[i,2]]for i in low]).reshape(-1,6)
  h=get(dp)
  print(iteration,'hits',len(h),'worst',max(l[relevant]/L0[relevant]),'num',len(ee),'low',q[:ix[2],2].min(),'delta',L(dp-start).max(),flush=True)
  stat(dp)
  if iteration>0 and not len(h):
   np.save(T/'pass5.npy',dp)
   if max(l[relevant]/L0[relevant])<1.82 and iteration>=2:break
  if len(h):active=np.unique(np.vstack([active,sat(h)]),axis=0)
  if iteration==0:pre=np.vstack([ce,extra,[0,N,1,0,0,-1000]])
  else:
   pre=np.unique(np.vstack([pre,ce,extra]),axis=0)
  total=np.vstack([pre,active])
  a,b=total[:,:2].astype(int).T;g=total[:,2:5];rhs=total[:,5]
  Z=incidence(a,b,N+1)[:,:N]
  lines0=A@q;mag=L(lines0)+1e-8
  read=C@mag;norm=lines0/mag[:,None]
  Lgrad=[(C@sp.diags(nn)@A)[isv]for nn in norm.T]
  Lgrad=sp.hstack([sp.csr_matrix((sum(isv),0))]+Lgrad)
  u=np.ravel(Lgrad@np.zeros(N*3))
  Y0=ls[isv]-read[isv]+Lgrad@(dp-start).T.ravel()
  w=np.unique(np.r_[np.flatnonzero((Z!=0).sum(0).A1),Lgrad.indices%N]);J=Z[:,w].tocsr()
  sub=np.zeros((N,len(w)));sub[w,np.arange(len(w))]=1.
  Q=M(sub)[w]
  GW=Lgrad[:,np.hstack([w,w+N,w+N*2])].toarray()
  F0=np.vstack([Q@t.T for t in np.split(GW,3,axis=1)])
  inv=np.linalg.inv(GW@F0+np.eye(len(Y0))*.19)
  bias=(F0@(inv@Y0)).reshape(3,-1).T
  y=rhs-np.sum(g*(J@(start[w]+bias)),1)
  take=y> -8.
  if not take.any():take[0]=True
  A1=J[take];V=g[take];Y=y[take]
  reg=np.where(np.arange(len(take))[take]<len(pre),.003,.0000001)
  def fn(k):
   t=A1.T@(k[:,None]*V);q=Q@t-(F0@(inv@(F0.T@t.T.ravel()))).reshape(3,-1).T
   return .5*np.sum(q*t)-k@Y+.5*(k@(k*reg)),np.sum(V*(A1@q),1)-Y+reg*k
  r=minimize(fn,np.zeros(len(Y)),bounds=[(0,None)]*len(Y),method='L-BFGS-B',jac=True,options={'maxiter':600,'ftol':1.e-12,'gtol':.00002})
  print('constraints',len(w),len(Y),r.nit,'min',r.jac.min(),flush=True)
  src=np.zeros_like(dp);src[w]=A1.T@(r.x[:,None]*V)
  src[w]+=(GW.T@(inv@(Y0-F0.T@src[w].T.ravel()))).reshape(3,-1).T
  dp=start+M(src)
  if L(dp-start).max()>25:break
solve()
